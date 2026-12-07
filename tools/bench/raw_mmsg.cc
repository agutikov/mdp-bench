// raw_mmsg: raw UDP over the loopback with sendmmsg/recvmmsg, rung 1a of the ladder of raw limits (docs/raw-programs.md). A
// busy loop over a pool built before the start: a datagram is 1 to 3 iovecs of configured sizes, a call carries --batch
// datagrams, the threads, sockets, buffers and pinning are options. No data is generated, no header, number, time or
// confirmation is written, nothing is verified: the sender sends what the memory holds, the receiver lets the kernel copy it
// into a buffer it never reads and counts. The sender counts calls and datagrams, the receiver what arrived; the loss is the
// difference and is reported. One JSON document of counters.

#include "raw_common.h"

#include <CLI/CLI.hpp>

#include <arpa/inet.h>
#include <netinet/in.h>
#include <sys/socket.h>

#include <algorithm>
#include <cerrno>
#include <cstring>
#include <deque>
#include <memory>
#include <thread>

#ifndef SOL_UDP
#define SOL_UDP 17
#endif
#ifndef UDP_SEGMENT
#define UDP_SEGMENT 103
#endif
#ifndef UDP_GRO
#define UDP_GRO 104
#endif

namespace {

using raw::bump;
using raw::get;

struct flags
{
    std::string role = "both", listen = "127.0.0.1:0", to;
    std::string iov = "1024";
    int batch = 32, send_batch = 0, recv_batch = 0;
    int send_threads = 1, recv_threads = 1;
    int tx_sockets = 0, rx_sockets = 0;
    bool reuseport = false;
    std::string connected = "on";
    int pool_calls = 1;
    uint64_t sndbuf = 0, rcvbuf = 0;
    std::string send_cpus, recv_cpus;
    std::string recv_wait = "spin";
    uint64_t recv_bytes = 0;
    int gso = 0;
    bool gro = false;
    bool send_dontwait = false;
    uint64_t count = 0;
    std::string duration = "3s", warmup = "500ms", linger = "200ms";
    std::string json;
};

// The flags as the threads use them.
struct config
{
    std::vector<size_t> sizes;
    size_t payload = 0; // bytes of a datagram (of a message, with --gso)
    unsigned dpm = 1;   // datagrams a message becomes (more than 1 with --gso)
    unsigned sbatch = 0, rbatch = 0;
    int tx_sockets = 0, rx_sockets = 0;
    bool connected = true, spin = true;
    size_t recv_bytes = 0;
    bool exact_bytes = false; // the receiver sums what it was given (--gso, --gro)
    int64_t duration = 0, warmup = 0, linger = 0;
    std::vector<int> send_cpus, recv_cpus;
    std::vector<int> tx_set, rx_set; // the CPUs of each side, once each
};

struct alignas(64) tx_stat
{
    std::atomic<uint64_t> calls{ 0 }, datagrams{ 0 }, partial{ 0 }, eagain{ 0 }, errors{ 0 };
    std::atomic<int> tid{ 0 };
    std::atomic<bool> done{ false };
    std::string error;
    pthread_t th{};
};

struct alignas(64) rx_stat
{
    std::atomic<uint64_t> calls{ 0 }, empty_calls{ 0 }, datagrams{ 0 }, bytes{ 0 }, errors{ 0 };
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
    memset(p.get(), 0xA5, bytes); // touched once, here: the pages are the program's before the clock starts
    return p;
}

sockaddr_in make_addr(const std::string& host, uint16_t port)
{
    sockaddr_in a{};
    a.sin_family = AF_INET;
    a.sin_port = htons(port);
    if (inet_pton(AF_INET, host.c_str(), &a.sin_addr) != 1) {
        throw std::invalid_argument("not an IPv4 address: " + host);
    }
    return a;
}

uint16_t port_of(int fd)
{
    sockaddr_in a{};
    socklen_t l = sizeof(a);
    getsockname(fd, reinterpret_cast<sockaddr*>(&a), &l);
    return ntohs(a.sin_port);
}

int buffer_of(int fd, int opt)
{
    int v = 0;
    socklen_t l = sizeof(v);
    getsockopt(fd, SOL_SOCKET, opt, &v, &l);
    return v;
}

// ---- the pool of a sender thread: every call's headers and iovecs, built once --------------------------------------------

struct tx_pool
{
    std::vector<region> regions; // one per iovec position
    std::vector<mmsghdr> mm;     // pool_calls x sbatch
    std::vector<iovec> iov;      // pool_calls x sbatch x nio
    sockaddr_in to{};
};

std::unique_ptr<tx_pool> build_pool(const config& c, int pool_calls, const sockaddr_in& to)
{
    auto p = std::make_unique<tx_pool>();
    p->to = to;
    const size_t nio = c.sizes.size(), per_call = c.sbatch, total = static_cast<size_t>(pool_calls) * per_call;
    for (size_t j = 0; j < nio; j++) {
        p->regions.push_back(make_region(total * c.sizes[j]));
    }
    p->mm.assign(total, mmsghdr{});
    p->iov.assign(total * nio, iovec{});
    for (size_t d = 0; d < total; d++) {
        for (size_t j = 0; j < nio; j++) {
            p->iov[d * nio + j] = { p->regions[j].get() + d * c.sizes[j], c.sizes[j] };
        }
        msghdr& h = p->mm[d].msg_hdr;
        h.msg_iov = &p->iov[d * nio];
        h.msg_iovlen = nio;
        if (!c.connected) {
            h.msg_name = &p->to;
            h.msg_namelen = sizeof(p->to);
        }
    }
    return p;
}

void pin(const std::vector<int>& cpus, int index)
{
    if (!cpus.empty()) {
        raw::pin_this_thread(cpus[static_cast<size_t>(index) % cpus.size()]);
    }
}

void sender_main(const flags& f, const config& c, control& ctl, int index, int fd, sockaddr_in to, tx_stat& st)
{
    try {
        pin(c.send_cpus, index);
        st.tid.store(raw::this_tid());
        auto pool = build_pool(c, f.pool_calls, to);
        ctl.ready.fetch_add(1);
        while (!ctl.go.load(std::memory_order_acquire)) {
            std::this_thread::yield();
        }
        const int flag = f.send_dontwait ? MSG_DONTWAIT : 0;
        uint64_t sent = 0;
        size_t call = 0;
        while (!ctl.stop_tx.load(std::memory_order_relaxed)) {
            unsigned vlen = c.sbatch;
            if (f.count != 0) {
                if (sent >= f.count) {
                    break;
                }
                vlen = static_cast<unsigned>(std::min<uint64_t>(vlen, (f.count - sent) / c.dpm));
            }
            const int r = sendmmsg(fd, &pool->mm[call * c.sbatch], vlen, flag);
            if (r < 0) {
                if (errno == EAGAIN || errno == ENOBUFS || errno == EINTR) {
                    bump(st.eagain);
                    continue;
                }
                bump(st.errors);
                st.error = std::string("sendmmsg: ") + strerror(errno);
                break;
            }
            bump(st.calls);
            bump(st.datagrams, static_cast<uint64_t>(r) * c.dpm);
            if (static_cast<unsigned>(r) < vlen) {
                bump(st.partial);
            }
            sent += static_cast<uint64_t>(r) * c.dpm;
            if (++call == static_cast<size_t>(f.pool_calls)) {
                call = 0;
            }
        }
    } catch (const std::exception& e) {
        st.error = e.what();
        ctl.ready.fetch_add(1);
    }
    st.done.store(true);
}

void receiver_main(const config& c, control& ctl, int index, int fd, rx_stat& st)
{
    try {
        pin(c.recv_cpus, index);
        st.tid.store(raw::this_tid());
        const size_t n = c.rbatch;
        region buf = make_region(n * c.recv_bytes);
        std::vector<iovec> iov(n);
        std::vector<mmsghdr> mm(n, mmsghdr{});
        std::vector<char> control_buf(c.exact_bytes ? n * 64 : 0);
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
            if (c.exact_bytes) { // the kernel rewrites the control length of every message
                for (size_t i = 0; i < n; i++) {
                    mm[i].msg_hdr.msg_control = control_buf.data() + i * 64;
                    mm[i].msg_hdr.msg_controllen = 64;
                }
            }
            const int r = recvmmsg(fd, mm.data(), static_cast<unsigned>(n), flag, nullptr);
            if (r < 0) {
                if (errno == EAGAIN || errno == EWOULDBLOCK || errno == EINTR) {
                    bump(st.empty_calls);
                    continue;
                }
                bump(st.errors);
                st.error = std::string("recvmmsg: ") + strerror(errno);
                break;
            }
            bump(st.calls);
            if (!c.exact_bytes) {
                bump(st.datagrams, static_cast<uint64_t>(r));
                continue;
            }
            uint64_t dg = 0, by = 0;
            for (int i = 0; i < r; i++) {
                const msghdr& h = mm[static_cast<size_t>(i)].msg_hdr;
                const uint64_t len = mm[static_cast<size_t>(i)].msg_len;
                uint64_t seg = 0;
                for (const cmsghdr* m = CMSG_FIRSTHDR(&h); m != nullptr;
                     m = CMSG_NXTHDR(const_cast<msghdr*>(&h), const_cast<cmsghdr*>(m))) {
                    if (m->cmsg_level == SOL_UDP && m->cmsg_type == UDP_GRO) {
                        uint16_t v = 0; // the segment size, a 16-bit value
                        memcpy(&v, CMSG_DATA(m), sizeof(v));
                        seg = v;
                    }
                }
                dg += seg > 0 ? (len + seg - 1) / seg : 1;
                by += len;
            }
            bump(st.datagrams, dg);
            bump(st.bytes, by);
        }
    } catch (const std::exception& e) {
        st.error = e.what();
        ctl.ready.fetch_add(1);
    }
}

// ---- sockets -------------------------------------------------------------------------------------------------------------

int rx_socket(const flags& f, const config& c, const std::string& host, uint16_t port)
{
    const int fd = socket(AF_INET, SOCK_DGRAM, 0);
    if (fd < 0) {
        throw std::runtime_error(std::string("socket: ") + strerror(errno));
    }
    int one = 1;
    if (f.reuseport) {
        setsockopt(fd, SOL_SOCKET, SO_REUSEPORT, &one, sizeof(one));
    }
    if (f.rcvbuf != 0) {
        const int v = static_cast<int>(f.rcvbuf);
        setsockopt(fd, SOL_SOCKET, SO_RCVBUF, &v, sizeof(v));
    }
    if (!c.spin) {
        timeval tv{ 0, 100'000 };
        setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
    }
    if (f.gro && setsockopt(fd, SOL_UDP, UDP_GRO, &one, sizeof(one)) != 0) {
        throw std::runtime_error(std::string("UDP_GRO: ") + strerror(errno));
    }
    sockaddr_in a = make_addr(host, port);
    if (bind(fd, reinterpret_cast<sockaddr*>(&a), sizeof(a)) != 0) {
        throw std::runtime_error("bind " + host + ":" + std::to_string(port) + ": " + strerror(errno));
    }
    return fd;
}

int tx_socket(const flags& f, const config& c, const sockaddr_in& to)
{
    const int fd = socket(AF_INET, SOCK_DGRAM, 0);
    if (fd < 0) {
        throw std::runtime_error(std::string("socket: ") + strerror(errno));
    }
    if (f.sndbuf != 0) {
        const int v = static_cast<int>(f.sndbuf);
        setsockopt(fd, SOL_SOCKET, SO_SNDBUF, &v, sizeof(v));
    }
    if (f.gso != 0) {
        const int v = f.gso;
        if (setsockopt(fd, SOL_UDP, UDP_SEGMENT, &v, sizeof(v)) != 0) {
            throw std::runtime_error(std::string("UDP_SEGMENT: ") + strerror(errno));
        }
    }
    if (c.connected && connect(fd, reinterpret_cast<const sockaddr*>(&to), sizeof(to)) != 0) {
        throw std::runtime_error(std::string("connect: ") + strerror(errno));
    }
    return fd;
}

// ---- the run ------------------------------------------------------------------------------------------------------------

struct snapshot
{
    int64_t t = 0;
    uint64_t tx_calls = 0, tx_datagrams = 0, rx_calls = 0, rx_empty = 0, rx_datagrams = 0, rx_bytes = 0;
    raw::cpu_times tx_cpu, rx_cpu;
    raw::busy_ticks tx_busy, rx_busy; // the pinned CPUs of each side, all their time
};

snapshot take(const std::deque<tx_stat>& tx, const std::deque<rx_stat>& rx, const config& c)
{
    snapshot s;
    s.t = raw::now_ns();
    for (const tx_stat& x : tx) {
        s.tx_calls += get(x.calls), s.tx_datagrams += get(x.datagrams);
    }
    for (const rx_stat& x : rx) {
        s.rx_calls += get(x.calls), s.rx_empty += get(x.empty_calls), s.rx_datagrams += get(x.datagrams),
            s.rx_bytes += get(x.bytes);
    }
    s.tx_cpu = raw::sample_threads(tx), s.rx_cpu = raw::sample_threads(rx);
    s.tx_busy = raw::read_busy(c.tx_set), s.rx_busy = raw::read_busy(c.rx_set);
    return s;
}

void sleep_ns(int64_t ns)
{
    std::this_thread::sleep_for(std::chrono::nanoseconds(ns));
}

void validate(const flags& f, config& c)
{
    if (f.role != "both" && f.role != "send" && f.role != "recv") {
        throw std::invalid_argument("--role is both, send or recv");
    }
    if (f.recv_wait != "spin" && f.recv_wait != "wait") {
        throw std::invalid_argument("--recv-wait is spin or wait");
    }
    if (f.connected != "on" && f.connected != "off") {
        throw std::invalid_argument("--connected is on or off");
    }
    c.sizes = raw::parse_sizes(f.iov, 3);
    for (size_t s : c.sizes) {
        c.payload += s;
    }
    c.sbatch = static_cast<unsigned>(f.send_batch > 0 ? f.send_batch : f.batch);
    c.rbatch = static_cast<unsigned>(f.recv_batch > 0 ? f.recv_batch : f.batch);
    if (f.batch < 1 || c.sbatch > 1024 || c.rbatch > 1024 || f.send_threads < 1 || f.recv_threads < 1 || f.pool_calls < 1) {
        throw std::invalid_argument("--batch from 1 to 1024; --send-threads, --recv-threads, --pool-calls from 1");
    }
    c.tx_sockets = f.tx_sockets > 0 ? f.tx_sockets : f.send_threads;
    c.rx_sockets = f.rx_sockets > 0 ? f.rx_sockets : f.recv_threads;
    if (c.tx_sockets > f.send_threads || c.rx_sockets > f.recv_threads) {
        throw std::invalid_argument(
            "more sockets than threads: --tx-sockets <= --send-threads, --rx-sockets <= --recv-threads");
    }
    c.connected = f.connected == "on";
    c.spin = f.recv_wait == "spin";
    if (c.payload > 65507) {
        throw std::invalid_argument("a datagram of at most 65507 bytes");
    }
    if (f.gso != 0) {
        c.dpm = static_cast<unsigned>((c.payload + static_cast<size_t>(f.gso) - 1) / static_cast<size_t>(f.gso));
        if (f.gso < 0 || c.dpm > 64) {
            throw std::invalid_argument("--gso: a segment size that cuts a message into at most 64 datagrams");
        }
        if (f.count != 0 && f.count % c.dpm != 0) {
            throw std::invalid_argument("--count is in datagrams and must be a multiple of the datagrams of a message (" +
                                        std::to_string(c.dpm) + ")");
        }
    }
    c.exact_bytes = f.gso != 0 || f.gro;
    c.recv_bytes = f.recv_bytes != 0 ? static_cast<size_t>(f.recv_bytes) : (f.gro ? 65536 : c.payload);
    c.duration = raw::parse_duration_ns(f.duration);
    c.warmup = raw::parse_duration_ns(f.warmup);
    c.linger = raw::parse_duration_ns(f.linger);
    if (f.count == 0 && c.duration == 0) {
        throw std::invalid_argument("--count or --duration");
    }
    if (f.role == "recv" && c.duration == 0) {
        throw std::invalid_argument("--role recv needs --duration");
    }
    if (f.role != "both" && f.role != "recv" && f.to.empty()) {
        throw std::invalid_argument("--role send needs --to HOST:PORT");
    }
    c.send_cpus = raw::parse_cpu_list(f.send_cpus);
    c.recv_cpus = raw::parse_cpu_list(f.recv_cpus);
    c.tx_set = raw::unique_cpus(c.send_cpus);
    c.rx_set = raw::unique_cpus(c.recv_cpus);
}

void side(raw::json& j, const char* key, const std::deque<tx_stat>& tx)
{
    j.begin_array(key);
    for (const tx_stat& s : tx) {
        j.begin().kv("calls", get(s.calls)).kv("datagrams", get(s.datagrams)).kv("partial", get(s.partial));
        j.kv("eagain", get(s.eagain)).kv("errors", get(s.errors)).kv("error", s.error).end();
    }
    j.end_array();
}

int run(const flags& f)
{
    config c;
    validate(f, c);
    const bool do_tx = f.role != "recv", do_rx = f.role != "send";
    std::string host = "127.0.0.1", port_text = "0";
    uint16_t base_port = 0;
    if (f.role == "recv") {
        raw::split_endpoint(f.listen, host, port_text);
        base_port = static_cast<uint16_t>(std::stoi(port_text));
    }
    if (f.role == "send") {
        raw::split_endpoint(f.to, host, port_text);
        base_port = static_cast<uint16_t>(std::stoi(port_text));
    }

    control ctl;
    std::deque<rx_stat> rxs;
    std::deque<tx_stat> txs;
    std::vector<int> rx_fds, tx_fds;
    std::vector<uint16_t> rx_ports;
    std::vector<std::thread> rx_threads, tx_threads;

    if (do_rx) {
        for (int k = 0; k < c.rx_sockets; k++) {
            uint16_t want = 0;
            if (f.reuseport && k > 0) {
                want = rx_ports[0];
            } else if (f.role == "recv" && base_port != 0) {
                want = static_cast<uint16_t>(base_port + (f.reuseport ? 0 : k));
            }
            rx_fds.push_back(rx_socket(f, c, host, want));
            rx_ports.push_back(port_of(rx_fds.back()));
        }
        for (int j = 0; j < f.recv_threads; j++) {
            rxs.emplace_back();
            rx_stat& st = rxs.back();
            rx_threads.emplace_back(
                receiver_main, std::cref(c), std::ref(ctl), j, rx_fds[static_cast<size_t>(j % c.rx_sockets)], std::ref(st));
            st.th = rx_threads.back().native_handle();
        }
        while (ctl.ready.load() < f.recv_threads) {
            sleep_ns(1'000'000);
        }
    }
    if (do_tx) {
        std::vector<sockaddr_in> targets;
        for (int t = 0; t < c.tx_sockets; t++) { // tx socket t feeds receive socket t mod rx-sockets
            const size_t k = static_cast<size_t>(t % c.rx_sockets);
            uint16_t port = 0;
            if (f.role == "both") {
                port = f.reuseport ? rx_ports[0] : rx_ports[k];
            } else {
                port = static_cast<uint16_t>(base_port + (f.reuseport ? 0 : k));
            }
            targets.push_back(make_addr(host, port));
            tx_fds.push_back(tx_socket(f, c, targets.back()));
        }
        for (int i = 0; i < f.send_threads; i++) {
            txs.emplace_back();
            tx_stat& st = txs.back();
            const size_t t = static_cast<size_t>(i % c.tx_sockets);
            tx_threads.emplace_back(
                sender_main, std::cref(f), std::cref(c), std::ref(ctl), i, tx_fds[t], targets[t], std::ref(st));
            st.th = tx_threads.back().native_handle();
        }
        while (ctl.ready.load() < f.recv_threads * (do_rx ? 1 : 0) + f.send_threads) {
            sleep_ns(1'000'000);
        }
    }

    snapshot s0, s1;
    ctl.go.store(true, std::memory_order_release);
    if (f.count != 0 && do_tx) { // the window is the run: from the start to the end of the last sender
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
    // what is in the queues of the receive sockets: wait until nothing has come for --linger
    if (do_rx && do_tx) {
        uint64_t last = 0;
        int64_t quiet_since = raw::now_ns();
        const int64_t give_up = raw::now_ns() + 10'000'000'000LL;
        for (;;) {
            uint64_t now_total = 0;
            for (const rx_stat& s : rxs) {
                now_total += get(s.datagrams);
            }
            const int64_t t = raw::now_ns();
            if (now_total != last) {
                last = now_total;
                quiet_since = t;
            }
            if (t - quiet_since >= c.linger || t > give_up) {
                break;
            }
            sleep_ns(5'000'000);
        }
    }
    ctl.stop_rx.store(true);
    for (std::thread& t : rx_threads) {
        t.join();
    }

    const double w = static_cast<double>(s1.t - s0.t) / 1e9;
    uint64_t tx_d = 0, tx_c = 0, rx_d = 0, rx_c = 0, rx_e = 0, rx_b = 0;
    for (const tx_stat& s : txs) {
        tx_d += get(s.datagrams), tx_c += get(s.calls);
    }
    for (const rx_stat& s : rxs) {
        rx_d += get(s.datagrams), rx_c += get(s.calls), rx_e += get(s.empty_calls), rx_b += get(s.bytes);
    }
    const uint64_t win_tx = s1.tx_datagrams - s0.tx_datagrams, win_rx = s1.rx_datagrams - s0.rx_datagrams;
    const double per_msg = static_cast<double>(c.payload) / c.dpm; // payload bytes of one datagram, nominal
    raw::json j;
    j.begin();
    j.kv("program", "raw_mmsg").kv("role", f.role);
    j.begin("config")
        .kv("iov", f.iov)
        .kv("payload", static_cast<uint64_t>(c.payload))
        .kv("iovecs", static_cast<uint64_t>(c.sizes.size()));
    j.kv("datagrams_per_message", c.dpm).kv("send_batch", c.sbatch).kv("recv_batch", c.rbatch);
    j.kv("send_threads", f.send_threads).kv("recv_threads", f.recv_threads).kv("tx_sockets", c.tx_sockets);
    j.kv("rx_sockets", c.rx_sockets).kv("reuseport", f.reuseport).kv("connected", c.connected).kv("pool_calls", f.pool_calls);
    j.kv("recv_wait", f.recv_wait).kv("recv_bytes", static_cast<uint64_t>(c.recv_bytes)).kv("gso", f.gso).kv("gro", f.gro);
    j.kv("send_dontwait", f.send_dontwait)
        .kv("count_per_thread", f.count)
        .kv("send_cpus", f.send_cpus)
        .kv("recv_cpus", f.recv_cpus);
    j.kv("sndbuf_requested", f.sndbuf).kv("rcvbuf_requested", f.rcvbuf);
    j.kv("sndbuf_kernel", tx_fds.empty() ? 0 : buffer_of(tx_fds[0], SO_SNDBUF));
    j.kv("rcvbuf_kernel", rx_fds.empty() ? 0 : buffer_of(rx_fds[0], SO_RCVBUF));
    j.list("rx_ports", std::vector<int>(rx_ports.begin(), rx_ports.end()));
    j.end();
    j.kv("window_s", w);
    j.begin("send").kv("calls", tx_c).kv("datagrams", tx_d);
    j.kv("bytes", tx_d / c.dpm * c.payload);
    side(j, "threads", txs);
    j.end();
    j.begin("recv").kv("calls", rx_c).kv("empty_calls", rx_e).kv("datagrams", rx_d);
    j.kv("bytes", c.exact_bytes ? rx_b : static_cast<uint64_t>(static_cast<double>(rx_d) * per_msg));
    j.kv("bytes_counted", c.exact_bytes);
    j.begin_array("threads");
    for (const rx_stat& s : rxs) {
        j.begin().kv("calls", get(s.calls)).kv("empty_calls", get(s.empty_calls)).kv("datagrams", get(s.datagrams));
        j.kv("errors", get(s.errors)).kv("error", s.error).end();
    }
    j.end_array();
    j.end();
    j.kv("lost", tx_d >= rx_d ? tx_d - rx_d : 0);
    j.kv("lost_in_window", win_tx >= win_rx ? win_tx - win_rx : 0);
    j.begin("window");
    j.kv("send_datagrams", win_tx).kv("send_calls", s1.tx_calls - s0.tx_calls).kv("recv_datagrams", win_rx);
    j.kv("recv_calls", s1.rx_calls - s0.rx_calls).kv("recv_empty_calls", s1.rx_empty - s0.rx_empty);
    j.end();
    j.begin("rates");
    j.kv("send_datagrams_per_s", w > 0 ? static_cast<double>(win_tx) / w : 0.0);
    j.kv("recv_datagrams_per_s", w > 0 ? static_cast<double>(win_rx) / w : 0.0);
    j.kv("send_payload_gbytes_per_s",
         w > 0 ? static_cast<double>(win_tx / c.dpm) * static_cast<double>(c.payload) / w / 1e9 : 0.0);
    j.kv("recv_payload_gbytes_per_s", w > 0 ? static_cast<double>(win_rx) * per_msg / w / 1e9 : 0.0);
    j.kv("send_datagrams_per_call",
         s1.tx_calls > s0.tx_calls ? static_cast<double>(win_tx) / static_cast<double>(s1.tx_calls - s0.tx_calls) : 0.0);
    j.kv("recv_datagrams_per_call",
         s1.rx_calls > s0.rx_calls ? static_cast<double>(win_rx) / static_cast<double>(s1.rx_calls - s0.rx_calls) : 0.0);
    j.end();
    auto cpu = [&](const char* key, const raw::cpu_times& a, const raw::cpu_times& b) {
        j.begin(key);
        j.kv("cores", w > 0 ? static_cast<double>(b.cpu_ns - a.cpu_ns) / 1e9 / w : 0.0);
        j.kv("user_cores", w > 0 ? static_cast<double>(b.user_ns - a.user_ns) / 1e9 / w : 0.0);
        j.kv("sys_cores", w > 0 ? static_cast<double>(b.sys_ns - a.sys_ns) / 1e9 / w : 0.0);
        j.end();
    };
    j.begin("cpu");
    cpu("send", s0.tx_cpu, s1.tx_cpu);
    cpu("recv", s0.rx_cpu, s1.rx_cpu);
    j.end();
    // the pinned CPUs of each side, softirq included (the thread clocks above do not count it); empty when not pinned
    auto busy = [&](const char* key, const raw::busy_ticks& x, const raw::busy_ticks& y, size_t n) {
        const double ticks = w * static_cast<double>(sysconf(_SC_CLK_TCK));
        auto share = [&](uint64_t a, uint64_t b) { return n > 0 && ticks > 0 ? static_cast<double>(b - a) / ticks : 0.0; };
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
            fprintf(stderr, "raw_mmsg: %s\n", s.error.c_str());
            return 1;
        }
    }
    for (const rx_stat& s : rxs) {
        if (!s.error.empty()) {
            fprintf(stderr, "raw_mmsg: %s\n", s.error.c_str());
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
    CLI::App app{ "raw_mmsg: raw UDP over the loopback with sendmmsg/recvmmsg; a busy loop over a pool, counters only" };
    flags f;
    app.add_option("--role", f.role, "both (the loopback), send or recv")->capture_default_str();
    app.add_option("--listen", f.listen, "role recv: HOST:PORT (a port of 0 is any; the sockets take the following ports)")
        ->capture_default_str();
    app.add_option("--to", f.to, "role send: HOST:PORT of the first receive socket");
    app.add_option("--iov", f.iov, "Sizes of the 1 to 3 iovecs of a datagram, comma separated")->capture_default_str();
    app.add_option("--batch", f.batch, "Datagrams per sendmmsg and recvmmsg call")->capture_default_str();
    app.add_option("--send-batch", f.send_batch, "Datagrams per sendmmsg call (default: --batch)");
    app.add_option("--recv-batch", f.recv_batch, "Datagrams per recvmmsg call (default: --batch)");
    app.add_option("--send-threads", f.send_threads, "Sender threads")->capture_default_str();
    app.add_option("--recv-threads", f.recv_threads, "Receiver threads")->capture_default_str();
    app.add_option("--tx-sockets", f.tx_sockets, "Sender sockets (default: one per thread)");
    app.add_option("--rx-sockets", f.rx_sockets, "Receive sockets (default: one per thread)");
    app.add_flag("--reuseport", f.reuseport, "The receive sockets share one port (SO_REUSEPORT)");
    app.add_option("--connected", f.connected, "Sender sockets connected: on or off")->capture_default_str();
    app.add_option("--pool-calls", f.pool_calls, "Distinct prebuilt calls a sender thread cycles")->capture_default_str();
    app.add_option("--sndbuf", f.sndbuf, "SO_SNDBUF requested (0: the default)")
        ->transform(CLI::AsSizeValue(false))
        ->capture_default_str();
    app.add_option("--rcvbuf", f.rcvbuf, "SO_RCVBUF requested (0: the default)")
        ->transform(CLI::AsSizeValue(false))
        ->capture_default_str();
    app.add_option("--send-cpus", f.send_cpus, "CPU list for the sender threads (cyclic); empty: not pinned");
    app.add_option("--recv-cpus", f.recv_cpus, "CPU list for the receiver threads (cyclic); empty: not pinned");
    app.add_option("--recv-wait", f.recv_wait, "spin (non-blocking loop) or wait (blocking, MSG_WAITFORONE)")
        ->capture_default_str();
    app.add_option("--recv-bytes", f.recv_bytes, "Receive buffer per datagram (default: the payload)")
        ->transform(CLI::AsSizeValue(false));
    app.add_option("--gso", f.gso, "UDP_SEGMENT: cut each message into datagrams of this size");
    app.add_flag("--gro", f.gro, "UDP_GRO on the receive sockets");
    app.add_flag("--send-dontwait", f.send_dontwait, "MSG_DONTWAIT on every sendmmsg (a full buffer is counted as eagain)");
    app.add_option("--count", f.count, "Datagrams per sender thread, then stop (0: a window of --duration)");
    app.add_option("--duration", f.duration, "The window, when --count is 0")->capture_default_str();
    app.add_option("--warmup", f.warmup, "Before the window")->capture_default_str();
    app.add_option("--linger", f.linger, "Quiet time of the receivers before the end")->capture_default_str();
    app.add_option("--json", f.json, "The document goes to this file (default: the standard output)");
    CLI11_PARSE(app, argc, argv);
    try {
        return run(f);
    } catch (const std::exception& e) {
        fprintf(stderr, "raw_mmsg: %s\n", e.what());
        return 2;
    }
}
