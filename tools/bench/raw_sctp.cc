// raw_sctp: raw SCTP over the loopback, rung 1s of the ladder of raw limits (docs/raw-programs.md). One-to-one style sockets
// (an association each), the message boundaries kept by the transport. The shape of raw_mmsg on an association: a busy loop
// over a pool built before the start, a message is 1 to 3 iovecs of configured sizes, a call carries --batch messages
// (sendmmsg/recvmmsg), the threads, associations, streams, buffers and pinning are options. No data is generated, nothing is
// numbered or verified: the sender sends what its memory holds, the receiver lets the kernel copy each message into a buffer it
// never reads and counts messages. At the end the senders shut their associations down and the receivers read to the end: what
// was sent arrived. One JSON document.

#include "raw_common.h"

#include <CLI/CLI.hpp>

#include <arpa/inet.h>
#include <netinet/in.h>
#include <netinet/sctp.h>
#include <sys/socket.h>

#include <algorithm>
#include <cerrno>
#include <cstring>
#include <deque>
#include <memory>
#include <thread>

namespace {

using raw::bump;
using raw::get;

struct flags
{
    std::string iov = "1024";
    int batch = 32;
    int send_threads = 1, recv_threads = 1, conns = 0, streams = 1;
    uint64_t sndbuf = 4 << 20, rcvbuf = 4 << 20; // the loss-free size: the audit of the buffers (the default windows drop and
                                                 // wait out a retransmission timer)
    std::string nodelay = "off"; // chunks are bundled into packets: the audit of SCTP_NODELAY, two to three times the rate
    std::string recv_wait = "spin";
    uint64_t recv_bytes = 0;
    std::string send_cpus, recv_cpus;
    uint64_t count = 0;
    std::string duration = "3s", warmup = "500ms";
    std::string json;
};

struct config
{
    std::vector<size_t> sizes;
    size_t payload = 0, recv_bytes = 0;
    bool spin = true, nodelay = true;
    int conns = 0;
    std::vector<int> send_cpus, recv_cpus;
    std::vector<int> tx_set, rx_set;
    int64_t duration = 0, warmup = 0;
};

struct alignas(64) tx_stat
{
    std::atomic<uint64_t> calls{ 0 }, messages{ 0 }, partial{ 0 }, errors{ 0 };
    std::atomic<int> tid{ 0 };
    std::atomic<bool> done{ false };
    std::string error;
    pthread_t th{};
};

struct alignas(64) rx_stat
{
    std::atomic<uint64_t> calls{ 0 }, empty_calls{ 0 }, messages{ 0 }, fragments{ 0 }, errors{ 0 };
    std::atomic<int> tid{ 0 };
    std::string error;
    pthread_t th{};
};

struct control
{
    std::atomic<int> ready{ 0 };
    std::atomic<bool> go{ false }, stop_tx{ false }, stop_rx{ false };
};

struct free_deleter
{
    void operator()(void* p) const { free(p); }
};
using region = std::unique_ptr<char, free_deleter>;

region make_region(size_t bytes)
{
    region p(static_cast<char*>(aligned_alloc(4096, (bytes + 4095) / 4096 * 4096)));
    if (!p) {
        throw std::runtime_error("cannot allocate the pool");
    }
    memset(p.get(), 0xA5, bytes);
    return p;
}

void pin(const std::vector<int>& cpus, int index)
{
    if (!cpus.empty()) {
        raw::pin_this_thread(cpus[static_cast<size_t>(index) % cpus.size()]);
    }
}

constexpr size_t control_bytes = CMSG_SPACE(sizeof(sctp_sndinfo));

void sender_main(const flags& f, const config& c, control& ctl, int index, int fd, tx_stat& st)
{
    try {
        pin(c.send_cpus, index);
        st.tid.store(raw::this_tid());
        const size_t nio = c.sizes.size(), batch = static_cast<size_t>(f.batch);
        std::vector<region> regions;
        for (size_t j = 0; j < nio; j++) {
            regions.push_back(make_region(batch * c.sizes[j]));
        }
        std::vector<iovec> iov(batch * nio);
        std::vector<mmsghdr> mm(batch, mmsghdr{});
        std::vector<char> ctl_buf(f.streams > 1 ? batch * control_bytes : 0);
        for (size_t d = 0; d < batch; d++) {
            for (size_t j = 0; j < nio; j++) {
                iov[d * nio + j] = { regions[j].get() + d * c.sizes[j], c.sizes[j] };
            }
            msghdr& h = mm[d].msg_hdr;
            h.msg_iov = &iov[d * nio];
            h.msg_iovlen = nio;
            if (f.streams > 1) { // the stream of every message of the pool is fixed here: round robin over the streams
                h.msg_control = ctl_buf.data() + d * control_bytes;
                h.msg_controllen = control_bytes;
                cmsghdr* m = CMSG_FIRSTHDR(&h);
                m->cmsg_level = IPPROTO_SCTP;
                m->cmsg_type = SCTP_SNDINFO;
                m->cmsg_len = CMSG_LEN(sizeof(sctp_sndinfo));
                sctp_sndinfo info{};
                info.snd_sid = static_cast<uint16_t>(d % static_cast<size_t>(f.streams));
                memcpy(CMSG_DATA(m), &info, sizeof(info));
            }
        }
        ctl.ready.fetch_add(1);
        while (!ctl.go.load(std::memory_order_acquire)) {
            std::this_thread::yield();
        }
        uint64_t sent = 0;
        while (!ctl.stop_tx.load(std::memory_order_relaxed)) {
            unsigned vlen = static_cast<unsigned>(batch);
            if (f.count != 0) {
                if (sent >= f.count) {
                    break;
                }
                vlen = static_cast<unsigned>(std::min<uint64_t>(vlen, f.count - sent));
            }
            const int r = sendmmsg(fd, mm.data(), vlen, MSG_NOSIGNAL);
            if (r < 0) {
                if (errno == EINTR) {
                    continue;
                }
                bump(st.errors);
                st.error = std::string("sendmmsg: ") + strerror(errno);
                break;
            }
            bump(st.calls);
            bump(st.messages, static_cast<uint64_t>(r));
            if (static_cast<unsigned>(r) < vlen) {
                bump(st.partial);
            }
            sent += static_cast<uint64_t>(r);
        }
    } catch (const std::exception& e) {
        st.error = e.what();
        ctl.ready.fetch_add(1);
    }
    st.done.store(true);
}

void receiver_main(const flags& f, const config& c, control& ctl, int index, int fd, rx_stat& st)
{
    try {
        pin(c.recv_cpus, index);
        st.tid.store(raw::this_tid());
        const size_t n = static_cast<size_t>(f.batch);
        region buf = make_region(n * c.recv_bytes);
        std::vector<iovec> iov(n);
        std::vector<mmsghdr> mm(n, mmsghdr{});
        for (size_t i = 0; i < n; i++) {
            iov[i] = { buf.get() + i * c.recv_bytes, c.recv_bytes };
            mm[i].msg_hdr.msg_iov = &iov[i];
            mm[i].msg_hdr.msg_iovlen = 1;
        }
        ctl.ready.fetch_add(1);
        while (!ctl.go.load(std::memory_order_acquire)) {
            std::this_thread::yield();
        }
        const int flag = c.spin ? MSG_DONTWAIT : MSG_WAITFORONE;
        while (!ctl.stop_rx.load(std::memory_order_relaxed)) {
            const int r = recvmmsg(fd, mm.data(), static_cast<unsigned>(n), flag, nullptr);
            if (r > 0) {
                bump(st.calls);
                uint64_t whole = 0, parts = 0;
                bool end = false;
                for (int i = 0; i < r; i++) {
                    if (mm[static_cast<size_t>(i)].msg_len == 0) {
                        end = true; // the association is shut down: an empty read
                        break;
                    }
                    // a message is whole when its last fragment came with the end-of-record flag
                    whole += (mm[static_cast<size_t>(i)].msg_hdr.msg_flags & MSG_EOR) != 0 ? 1 : 0;
                    parts++;
                }
                bump(st.messages, whole);
                bump(st.fragments, parts - whole);
                if (end) {
                    break;
                }
            } else if (r == 0) {
                break;
            } else if (errno == EAGAIN || errno == EWOULDBLOCK || errno == EINTR) {
                bump(st.empty_calls);
            } else {
                bump(st.errors);
                st.error = std::string("recvmmsg: ") + strerror(errno);
                break;
            }
        }
    } catch (const std::exception& e) {
        st.error = e.what();
        ctl.ready.fetch_add(1);
    }
}

struct snapshot
{
    int64_t t = 0;
    uint64_t tx_calls = 0, tx_messages = 0, rx_calls = 0, rx_empty = 0, rx_messages = 0;
    raw::cpu_times tx_cpu, rx_cpu;
    raw::busy_ticks tx_busy, rx_busy;
};

snapshot take(const std::deque<tx_stat>& tx, const std::deque<rx_stat>& rx, const config& c)
{
    snapshot s;
    s.t = raw::now_ns();
    for (const tx_stat& x : tx) {
        s.tx_calls += get(x.calls), s.tx_messages += get(x.messages);
    }
    for (const rx_stat& x : rx) {
        s.rx_calls += get(x.calls), s.rx_empty += get(x.empty_calls), s.rx_messages += get(x.messages);
    }
    s.tx_cpu = raw::sample_threads(tx), s.rx_cpu = raw::sample_threads(rx);
    s.tx_busy = raw::read_busy(c.tx_set), s.rx_busy = raw::read_busy(c.rx_set);
    return s;
}

// The host-wide counters of the SCTP stack that say a window was too small: retransmissions and expired retransmission timers.
// Nothing else of the host should use SCTP while a program runs, so the difference over the run is the run's.
struct sctp_counters
{
    uint64_t fast_retransmits = 0, t3_expireds = 0, t3_retransmits = 0, delayed_sack_expireds = 0;
};

sctp_counters read_counters()
{
    sctp_counters c;
    FILE* f = fopen("/proc/net/sctp/snmp", "r");
    if (f == nullptr) {
        return c;
    }
    char name[128];
    unsigned long long v = 0;
    while (fscanf(f, "%127s %llu", name, &v) == 2) {
        const std::string n = name;
        if (n == "SctpFastRetransmits") {
            c.fast_retransmits = v;
        } else if (n == "SctpT3RtxExpireds") {
            c.t3_expireds = v;
        } else if (n == "SctpT3Retransmits") {
            c.t3_retransmits = v;
        } else if (n == "SctpDelaySackExpireds") {
            c.delayed_sack_expireds = v;
        }
    }
    fclose(f);
    return c;
}

void sleep_ns(int64_t ns)
{
    std::this_thread::sleep_for(std::chrono::nanoseconds(ns));
}

void validate(const flags& f, config& c)
{
    if (f.recv_wait != "spin" && f.recv_wait != "wait") {
        throw std::invalid_argument("--recv-wait is spin or wait");
    }
    if (f.nodelay != "on" && f.nodelay != "off") {
        throw std::invalid_argument("--nodelay is on or off");
    }
    c.sizes = raw::parse_sizes(f.iov, 3);
    for (size_t s : c.sizes) {
        c.payload += s;
    }
    if (c.payload > 65535) {
        throw std::invalid_argument("a message of at most 65535 bytes");
    }
    if (f.batch < 1 || f.batch > 1024 || f.send_threads < 1 || f.recv_threads < 1 || f.streams < 1 || f.streams > 65535) {
        throw std::invalid_argument("--batch from 1 to 1024; --send-threads, --recv-threads, --streams from 1");
    }
    c.conns = f.conns > 0 ? f.conns : std::min(f.send_threads, f.recv_threads);
    if (c.conns > f.send_threads || c.conns > f.recv_threads) {
        throw std::invalid_argument(
            "--conns is at most --send-threads and --recv-threads: every association has a writer and a reader");
    }
    c.spin = f.recv_wait == "spin";
    c.nodelay = f.nodelay == "on";
    c.recv_bytes = f.recv_bytes != 0 ? static_cast<size_t>(f.recv_bytes) : c.payload;
    c.duration = raw::parse_duration_ns(f.duration);
    c.warmup = raw::parse_duration_ns(f.warmup);
    if (f.count == 0 && c.duration == 0) {
        throw std::invalid_argument("--count or --duration");
    }
    c.send_cpus = raw::parse_cpu_list(f.send_cpus);
    c.recv_cpus = raw::parse_cpu_list(f.recv_cpus);
    c.tx_set = raw::unique_cpus(c.send_cpus);
    c.rx_set = raw::unique_cpus(c.recv_cpus);
}

int buffer_of(int fd, int opt)
{
    int v = 0;
    socklen_t l = sizeof(v);
    getsockopt(fd, SOL_SOCKET, opt, &v, &l);
    return v;
}

int sctp_socket(const flags& f, const config& c, bool receiver_side)
{
    const int fd = socket(AF_INET, SOCK_STREAM, IPPROTO_SCTP);
    if (fd < 0) {
        throw std::runtime_error(std::string("socket(SCTP): ") + strerror(errno) + " (is the sctp module available?)");
    }
    sctp_initmsg init{};
    init.sinit_num_ostreams = static_cast<uint16_t>(f.streams);
    init.sinit_max_instreams = static_cast<uint16_t>(f.streams);
    setsockopt(fd, IPPROTO_SCTP, SCTP_INITMSG, &init, sizeof(init));
    if (receiver_side && f.rcvbuf != 0) {
        const int v = static_cast<int>(f.rcvbuf);
        setsockopt(fd, SOL_SOCKET, SO_RCVBUF, &v, sizeof(v));
    }
    if (!receiver_side && f.sndbuf != 0) {
        const int v = static_cast<int>(f.sndbuf);
        setsockopt(fd, SOL_SOCKET, SO_SNDBUF, &v, sizeof(v));
    }
    const int nd = c.nodelay ? 1 : 0;
    setsockopt(fd, IPPROTO_SCTP, SCTP_NODELAY, &nd, sizeof(nd));
    return fd;
}

int run(const flags& f)
{
    config c;
    validate(f, c);
    const int lfd = sctp_socket(f, c, true);
    sockaddr_in a{};
    a.sin_family = AF_INET;
    inet_pton(AF_INET, "127.0.0.1", &a.sin_addr);
    if (bind(lfd, reinterpret_cast<sockaddr*>(&a), sizeof(a)) != 0 || listen(lfd, 128) != 0) {
        throw std::runtime_error(std::string("listen: ") + strerror(errno));
    }
    socklen_t al = sizeof(a);
    getsockname(lfd, reinterpret_cast<sockaddr*>(&a), &al);
    std::vector<int> tx_fds, rx_fds;
    for (int k = 0; k < c.conns; k++) {
        const int cfd = sctp_socket(f, c, false);
        if (f.rcvbuf != 0) {
            const int v = static_cast<int>(f.rcvbuf);
            setsockopt(cfd, SOL_SOCKET, SO_RCVBUF, &v, sizeof(v));
        }
        if (connect(cfd, reinterpret_cast<sockaddr*>(&a), sizeof(a)) != 0) {
            throw std::runtime_error(std::string("connect: ") + strerror(errno));
        }
        const int sfd = accept(lfd, nullptr, nullptr);
        if (sfd < 0) {
            throw std::runtime_error(std::string("accept: ") + strerror(errno));
        }
        if (!c.spin) {
            timeval tv{ 0, 100'000 };
            setsockopt(sfd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
        }
        tx_fds.push_back(cfd);
        rx_fds.push_back(sfd);
    }
    close(lfd);

    control ctl;
    std::deque<tx_stat> txs;
    std::deque<rx_stat> rxs;
    std::vector<std::thread> tx_threads, rx_threads;
    for (int j = 0; j < f.recv_threads; j++) {
        rxs.emplace_back();
        rx_stat& st = rxs.back();
        rx_threads.emplace_back(receiver_main,
                                std::cref(f),
                                std::cref(c),
                                std::ref(ctl),
                                j,
                                rx_fds[static_cast<size_t>(j % c.conns)],
                                std::ref(st));
        st.th = rx_threads.back().native_handle();
    }
    for (int i = 0; i < f.send_threads; i++) {
        txs.emplace_back();
        tx_stat& st = txs.back();
        tx_threads.emplace_back(
            sender_main, std::cref(f), std::cref(c), std::ref(ctl), i, tx_fds[static_cast<size_t>(i % c.conns)], std::ref(st));
        st.th = tx_threads.back().native_handle();
    }
    while (ctl.ready.load() < f.recv_threads + f.send_threads) {
        sleep_ns(1'000'000);
    }

    snapshot s0, s1;
    const sctp_counters k0 = read_counters();
    ctl.go.store(true, std::memory_order_release);
    if (f.count != 0) {
        s0 = take(txs, rxs, c);
        for (;;) {
            bool all = true;
            for (const tx_stat& s : txs) {
                all = all && s.done.load();
            }
            if (all) {
                break;
            }
            sleep_ns(200'000);
        }
        s1 = take(txs, rxs, c);
    } else {
        sleep_ns(c.warmup);
        s0 = take(txs, rxs, c);
        sleep_ns(c.duration);
        s1 = take(txs, rxs, c);
    }
    ctl.stop_tx.store(true);
    for (std::thread& t : tx_threads) {
        t.join();
    }
    for (int fd : tx_fds) {
        shutdown(fd, SHUT_WR);
    }
    for (std::thread& t : rx_threads) {
        t.join();
    }

    const sctp_counters k1 = read_counters();
    const double w = static_cast<double>(s1.t - s0.t) / 1e9;
    uint64_t tx_m = 0, tx_c = 0, tx_p = 0, rx_m = 0, rx_c = 0, rx_e = 0, rx_f = 0;
    for (const tx_stat& s : txs) {
        tx_m += get(s.messages), tx_c += get(s.calls), tx_p += get(s.partial);
    }
    for (const rx_stat& s : rxs) {
        rx_m += get(s.messages), rx_c += get(s.calls), rx_e += get(s.empty_calls), rx_f += get(s.fragments);
    }
    const uint64_t win_tx = s1.tx_messages - s0.tx_messages, win_rx = s1.rx_messages - s0.rx_messages;
    const double psize = static_cast<double>(c.payload);
    raw::json j;
    j.begin();
    j.kv("program", "raw_sctp");
    j.begin("config")
        .kv("iov", f.iov)
        .kv("payload", static_cast<uint64_t>(c.payload))
        .kv("iovecs", static_cast<uint64_t>(c.sizes.size()));
    j.kv("batch", f.batch)
        .kv("send_threads", f.send_threads)
        .kv("recv_threads", f.recv_threads)
        .kv("conns", c.conns)
        .kv("streams", f.streams);
    j.kv("recv_wait", f.recv_wait).kv("nodelay", c.nodelay).kv("recv_bytes", static_cast<uint64_t>(c.recv_bytes));
    j.kv("count_per_thread", f.count).kv("send_cpus", f.send_cpus).kv("recv_cpus", f.recv_cpus);
    j.kv("sndbuf_requested", f.sndbuf).kv("rcvbuf_requested", f.rcvbuf);
    j.kv("sndbuf_kernel", tx_fds.empty() ? 0 : buffer_of(tx_fds[0], SO_SNDBUF));
    j.kv("rcvbuf_kernel", rx_fds.empty() ? 0 : buffer_of(rx_fds[0], SO_RCVBUF));
    j.end();
    j.kv("window_s", w);
    j.begin("send").kv("calls", tx_c).kv("messages", tx_m).kv("bytes", tx_m * c.payload).kv("partial", tx_p);
    j.begin_array("threads");
    for (const tx_stat& s : txs) {
        j.begin()
            .kv("calls", get(s.calls))
            .kv("messages", get(s.messages))
            .kv("partial", get(s.partial))
            .kv("errors", get(s.errors));
        j.kv("error", s.error).end();
    }
    j.end_array();
    j.end();
    j.begin("recv")
        .kv("calls", rx_c)
        .kv("empty_calls", rx_e)
        .kv("messages", rx_m)
        .kv("fragments", rx_f)
        .kv("bytes", rx_m * c.payload);
    j.begin_array("threads");
    for (const rx_stat& s : rxs) {
        j.begin()
            .kv("calls", get(s.calls))
            .kv("empty_calls", get(s.empty_calls))
            .kv("messages", get(s.messages))
            .kv("errors", get(s.errors));
        j.kv("error", s.error).end();
    }
    j.end_array();
    j.end();
    j.kv("lost", tx_m >= rx_m ? tx_m - rx_m : 0);
    j.begin("sctp_stack"); // host-wide counters over the whole run: a retransmission means a window was too small and the rate
                           // has a stall in it
    j.kv("fast_retransmits", k1.fast_retransmits - k0.fast_retransmits)
        .kv("t3_retransmits", k1.t3_retransmits - k0.t3_retransmits);
    j.kv("t3_expireds", k1.t3_expireds - k0.t3_expireds)
        .kv("delayed_sack_expireds", k1.delayed_sack_expireds - k0.delayed_sack_expireds)
        .end();
    j.begin("window").kv("send_messages", win_tx).kv("send_calls", s1.tx_calls - s0.tx_calls).kv("recv_messages", win_rx);
    j.kv("recv_calls", s1.rx_calls - s0.rx_calls).kv("recv_empty_calls", s1.rx_empty - s0.rx_empty).end();
    j.begin("rates");
    j.kv("send_messages_per_s", w > 0 ? static_cast<double>(win_tx) / w : 0.0);
    j.kv("recv_messages_per_s", w > 0 ? static_cast<double>(win_rx) / w : 0.0);
    j.kv("send_payload_gbytes_per_s", w > 0 ? static_cast<double>(win_tx) * psize / w / 1e9 : 0.0);
    j.kv("recv_payload_gbytes_per_s", w > 0 ? static_cast<double>(win_rx) * psize / w / 1e9 : 0.0);
    j.kv("send_messages_per_call",
         s1.tx_calls > s0.tx_calls ? static_cast<double>(win_tx) / static_cast<double>(s1.tx_calls - s0.tx_calls) : 0.0);
    j.kv("recv_messages_per_call",
         s1.rx_calls > s0.rx_calls ? static_cast<double>(win_rx) / static_cast<double>(s1.rx_calls - s0.rx_calls) : 0.0);
    j.end();
    auto cpu = [&](const char* key, const raw::cpu_times& x, const raw::cpu_times& y) {
        j.begin(key);
        j.kv("cores", w > 0 ? static_cast<double>(y.cpu_ns - x.cpu_ns) / 1e9 / w : 0.0);
        j.kv("user_cores", w > 0 ? static_cast<double>(y.user_ns - x.user_ns) / 1e9 / w : 0.0);
        j.kv("sys_cores", w > 0 ? static_cast<double>(y.sys_ns - x.sys_ns) / 1e9 / w : 0.0);
        j.end();
    };
    j.begin("cpu");
    cpu("send", s0.tx_cpu, s1.tx_cpu);
    cpu("recv", s0.rx_cpu, s1.rx_cpu);
    j.end();
    auto busy = [&](const char* key, const raw::busy_ticks& x, const raw::busy_ticks& y, size_t n) {
        const double ticks = w * static_cast<double>(sysconf(_SC_CLK_TCK));
        auto share = [&](uint64_t p, uint64_t q) { return n > 0 && ticks > 0 ? static_cast<double>(q - p) / ticks : 0.0; };
        j.begin(key).kv("cpus", static_cast<uint64_t>(n));
        j.kv("busy_cores", share(x.user + x.system + x.irq + x.softirq, y.user + y.system + y.irq + y.softirq));
        j.kv("user_cores", share(x.user, y.user)).kv("system_cores", share(x.system, y.system));
        j.kv("irq_cores", share(x.irq, y.irq)).kv("softirq_cores", share(x.softirq, y.softirq)).end();
    };
    j.begin("cpu_busy");
    busy("send", s0.tx_busy, s1.tx_busy, c.tx_set.size());
    busy("recv", s0.rx_busy, s1.rx_busy, c.rx_set.size());
    j.end();
    j.end();
    raw::write_document(f.json, j.text());
    for (const tx_stat& s : txs) {
        if (!s.error.empty()) {
            fprintf(stderr, "raw_sctp: %s\n", s.error.c_str());
            return 1;
        }
    }
    for (const rx_stat& s : rxs) {
        if (!s.error.empty()) {
            fprintf(stderr, "raw_sctp: %s\n", s.error.c_str());
            return 1;
        }
    }
    for (int fd : tx_fds) {
        close(fd);
    }
    for (int fd : rx_fds) {
        close(fd);
    }
    return 0;
}

} // namespace

int main(int argc, char** argv)
{
    CLI::App app{ "raw_sctp: raw SCTP over the loopback, message boundaries kept; a busy loop over a pool, counters only" };
    flags f;
    app.add_option("--iov", f.iov, "Sizes of the 1 to 3 iovecs of a message, comma separated")->capture_default_str();
    app.add_option("--batch", f.batch, "Messages per sendmmsg and recvmmsg call")->capture_default_str();
    app.add_option("--send-threads", f.send_threads, "Sender threads")->capture_default_str();
    app.add_option("--recv-threads", f.recv_threads, "Receiver threads")->capture_default_str();
    app.add_option("--conns", f.conns, "Associations (default: the smaller of the thread counts)");
    app.add_option("--streams", f.streams, "Streams of an association (messages go round robin over them)")
        ->capture_default_str();
    app.add_option("--sndbuf", f.sndbuf, "SO_SNDBUF requested (0: the kernel's default)")
        ->transform(CLI::AsSizeValue(false))
        ->capture_default_str();
    app.add_option("--rcvbuf", f.rcvbuf, "SO_RCVBUF requested (0: the kernel's default)")
        ->transform(CLI::AsSizeValue(false))
        ->capture_default_str();
    app.add_option(
           "--nodelay", f.nodelay, "SCTP_NODELAY: on (every chunk at once) or off (the stack bundles chunks into packets)")
        ->capture_default_str();
    app.add_option("--recv-wait", f.recv_wait, "spin (non-blocking loop) or wait (blocking, MSG_WAITFORONE)")
        ->capture_default_str();
    app.add_option("--recv-bytes", f.recv_bytes, "Receive buffer per message (default: the payload)")
        ->transform(CLI::AsSizeValue(false));
    app.add_option("--send-cpus", f.send_cpus, "CPU list for the sender threads (cyclic); empty: not pinned");
    app.add_option("--recv-cpus", f.recv_cpus, "CPU list for the receiver threads (cyclic); empty: not pinned");
    app.add_option("--count", f.count, "Messages per sender thread, then stop (0: a window of --duration)");
    app.add_option("--duration", f.duration, "The window, when --count is 0")->capture_default_str();
    app.add_option("--warmup", f.warmup, "Before the window")->capture_default_str();
    app.add_option("--json", f.json, "The document goes to this file (default: the standard output)");
    CLI11_PARSE(app, argc, argv);
    try {
        return run(f);
    } catch (const std::exception& e) {
        fprintf(stderr, "raw_sctp: %s\n", e.what());
        return 2;
    }
}
