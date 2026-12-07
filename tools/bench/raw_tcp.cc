// raw_tcp: raw TCP over the loopback with writev/sendmsg and no framing, rung 1b of the ladder of raw limits
// (docs/raw-programs.md). The same shape as raw_mmsg on a stream: a busy loop over a pool built before the start, a message is
// 1 to 3 iovecs of configured sizes, a call carries --batch messages, the threads, connections, buffers and pinning are
// options. The sender writes what the memory holds; the receiver reads into a buffer it never looks at and counts bytes and
// reads. A stream has no packets: the messages of the rate are the bytes over the message size. At the end the senders shut
// their connections down and the receivers read to the end of the stream, so the bytes received are all the bytes sent. One
// JSON document.

#include "raw_common.h"

#include <CLI/CLI.hpp>

#include <arpa/inet.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <sys/socket.h>
#include <sys/uio.h>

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
    int batch = 0; // 0: 512 messages, or as many as 1024 iovecs allow
    int send_threads = 1, recv_threads = 1, conns = 0;
    std::string call = "writev";
    uint64_t sndbuf = 0, rcvbuf = 0;
    std::string nodelay = "on";
    uint64_t read_bytes = 65536;
    uint64_t rcvlowat = 0; // SO_RCVLOWAT of the receiving sockets (0: not set)
    std::string recv_wait = "spin";
    std::string send_cpus, recv_cpus;
    uint64_t count = 0;
    std::string duration = "3s", warmup = "500ms";
    std::string json;
};

struct config
{
    std::vector<size_t> sizes;
    size_t payload = 0, call_bytes = 0;
    bool spin = true, sendmsg = false, nodelay = true;
    int conns = 0;
    std::vector<int> send_cpus, recv_cpus;
    std::vector<int> tx_set, rx_set; // the CPUs of each side, once each
    int64_t duration = 0, warmup = 0;
};

struct alignas(64) tx_stat
{
    std::atomic<uint64_t> calls{ 0 }, bytes{ 0 }, partial{ 0 }, errors{ 0 };
    std::atomic<int> tid{ 0 };
    std::atomic<bool> done{ false };
    std::string error;
    pthread_t th{};
};

struct alignas(64) rx_stat
{
    std::atomic<uint64_t> reads{ 0 }, empty_reads{ 0 }, bytes{ 0 }, errors{ 0 };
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

// The first `want` bytes of the iovecs `in`, as iovecs in `out`; returns how many.
size_t trim(const std::vector<iovec>& in, size_t want, std::vector<iovec>& out)
{
    size_t n = 0;
    for (const iovec& v : in) {
        if (want == 0) {
            break;
        }
        const size_t take = std::min(want, v.iov_len);
        out[n++] = { v.iov_base, take };
        want -= take;
    }
    return n;
}

void sender_main(const flags& f, const config& c, control& ctl, int index, int fd, tx_stat& st)
{
    try {
        pin(c.send_cpus, index);
        st.tid.store(raw::this_tid());
        const size_t nio = c.sizes.size(), per_call = static_cast<size_t>(f.batch);
        std::vector<region> regions;
        for (size_t j = 0; j < nio; j++) {
            regions.push_back(make_region(per_call * c.sizes[j]));
        }
        std::vector<iovec> iov(per_call * nio), tail(per_call * nio);
        for (size_t d = 0; d < per_call; d++) {
            for (size_t j = 0; j < nio; j++) {
                iov[d * nio + j] = { regions[j].get() + d * c.sizes[j], c.sizes[j] };
            }
        }
        ctl.ready.fetch_add(1);
        while (!ctl.go.load(std::memory_order_acquire)) {
            std::this_thread::yield();
        }
        const uint64_t quota = f.count * c.payload; // bytes, when counted
        uint64_t sent = 0;
        while (!ctl.stop_tx.load(std::memory_order_relaxed)) {
            const iovec* v = iov.data();
            size_t n = iov.size(), want = c.call_bytes;
            if (f.count != 0) {
                if (sent >= quota) {
                    break;
                }
                if (quota - sent < c.call_bytes) {
                    want = quota - sent;
                    n = trim(iov, want, tail);
                    v = tail.data();
                }
            }
            ssize_t r = 0;
            if (c.sendmsg) {
                msghdr h{};
                h.msg_iov = const_cast<iovec*>(v);
                h.msg_iovlen = n;
                r = sendmsg(fd, &h, MSG_NOSIGNAL);
            } else {
                r = writev(fd, v, static_cast<int>(n));
            }
            if (r < 0) {
                if (errno == EINTR) {
                    continue;
                }
                bump(st.errors);
                st.error = std::string(c.sendmsg ? "sendmsg: " : "writev: ") + strerror(errno);
                break;
            }
            bump(st.calls);
            bump(st.bytes, static_cast<uint64_t>(r));
            if (static_cast<size_t>(r) < want) {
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
        region buf = make_region(static_cast<size_t>(f.read_bytes));
        ctl.ready.fetch_add(1);
        while (!ctl.go.load(std::memory_order_acquire)) {
            std::this_thread::yield();
        }
        const int flag = c.spin ? MSG_DONTWAIT : 0;
        while (!ctl.stop_rx.load(std::memory_order_relaxed)) {
            const ssize_t r = recv(fd, buf.get(), static_cast<size_t>(f.read_bytes), flag);
            if (r > 0) {
                bump(st.reads);
                bump(st.bytes, static_cast<uint64_t>(r));
            } else if (r == 0) {
                break; // the end of the stream
            } else if (errno == EAGAIN || errno == EWOULDBLOCK || errno == EINTR) {
                bump(st.empty_reads);
            } else {
                bump(st.errors);
                st.error = std::string("recv: ") + strerror(errno);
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
    uint64_t tx_calls = 0, tx_bytes = 0, rx_reads = 0, rx_empty = 0, rx_bytes = 0;
    raw::cpu_times tx_cpu, rx_cpu;
    raw::busy_ticks tx_busy, rx_busy; // the pinned CPUs of each side, all their time
};

snapshot take(const std::deque<tx_stat>& tx, const std::deque<rx_stat>& rx, const config& c)
{
    snapshot s;
    s.t = raw::now_ns();
    for (const tx_stat& x : tx) {
        s.tx_calls += get(x.calls), s.tx_bytes += get(x.bytes);
    }
    for (const rx_stat& x : rx) {
        s.rx_reads += get(x.reads), s.rx_empty += get(x.empty_reads), s.rx_bytes += get(x.bytes);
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
    if (f.recv_wait != "spin" && f.recv_wait != "wait") {
        throw std::invalid_argument("--recv-wait is spin or wait");
    }
    if (f.call != "writev" && f.call != "sendmsg") {
        throw std::invalid_argument("--call is writev or sendmsg");
    }
    if (f.nodelay != "on" && f.nodelay != "off") {
        throw std::invalid_argument("--nodelay is on or off");
    }
    c.sizes = raw::parse_sizes(f.iov, 3);
    for (size_t s : c.sizes) {
        c.payload += s;
    }
    if (f.batch < 1 || static_cast<size_t>(f.batch) * c.sizes.size() > 1024 || f.send_threads < 1 || f.recv_threads < 1 ||
        f.read_bytes < 1) {
        throw std::invalid_argument("--batch x iovecs at most 1024 (IOV_MAX); --send-threads, --recv-threads from 1");
    }
    c.call_bytes = c.payload * static_cast<size_t>(f.batch);
    c.conns = f.conns > 0 ? f.conns : std::min(f.send_threads, f.recv_threads);
    if (c.conns > f.send_threads || c.conns > f.recv_threads) {
        throw std::invalid_argument(
            "--conns is at most --send-threads and --recv-threads: every connection has a writer and a reader");
    }
    c.spin = f.recv_wait == "spin";
    c.sendmsg = f.call == "sendmsg";
    c.nodelay = f.nodelay == "on";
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

int run(const flags& f)
{
    config c;
    validate(f, c);
    // the listener, then the connections: every buffer size is set before the connection exists (the window scale is fixed
    // then)
    const int lfd = socket(AF_INET, SOCK_STREAM, 0);
    if (lfd < 0) {
        throw std::runtime_error(std::string("socket: ") + strerror(errno));
    }
    if (f.rcvbuf != 0) {
        const int v = static_cast<int>(f.rcvbuf);
        setsockopt(lfd, SOL_SOCKET, SO_RCVBUF, &v, sizeof(v));
    }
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
        const int cfd = socket(AF_INET, SOCK_STREAM, 0);
        if (f.sndbuf != 0) {
            const int v = static_cast<int>(f.sndbuf);
            setsockopt(cfd, SOL_SOCKET, SO_SNDBUF, &v, sizeof(v));
        }
        const int nd = c.nodelay ? 1 : 0;
        setsockopt(cfd, IPPROTO_TCP, TCP_NODELAY, &nd, sizeof(nd));
        if (connect(cfd, reinterpret_cast<sockaddr*>(&a), sizeof(a)) != 0) {
            throw std::runtime_error(std::string("connect: ") + strerror(errno));
        }
        const int sfd = accept(lfd, nullptr, nullptr);
        if (sfd < 0) {
            throw std::runtime_error(std::string("accept: ") + strerror(errno));
        }
        if (f.rcvlowat != 0) {
            const int v = static_cast<int>(f.rcvlowat);
            if (setsockopt(sfd, SOL_SOCKET, SO_RCVLOWAT, &v, sizeof(v)) != 0) {
                throw std::runtime_error(std::string("SO_RCVLOWAT: ") + strerror(errno));
            }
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
    ctl.go.store(true, std::memory_order_release);
    if (f.count != 0) { // the window is the run: from the start to the end of the last sender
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
    for (std::thread& t : rx_threads) { // each reads to the end of its stream
        t.join();
    }

    const double w = static_cast<double>(s1.t - s0.t) / 1e9;
    uint64_t tx_b = 0, tx_c = 0, tx_p = 0, rx_b = 0, rx_r = 0, rx_e = 0;
    for (const tx_stat& s : txs) {
        tx_b += get(s.bytes), tx_c += get(s.calls), tx_p += get(s.partial);
    }
    for (const rx_stat& s : rxs) {
        rx_b += get(s.bytes), rx_r += get(s.reads), rx_e += get(s.empty_reads);
    }
    const uint64_t win_tx = s1.tx_bytes - s0.tx_bytes, win_rx = s1.rx_bytes - s0.rx_bytes;
    const double psize = static_cast<double>(c.payload);
    raw::json j;
    j.begin();
    j.kv("program", "raw_tcp");
    j.begin("config")
        .kv("iov", f.iov)
        .kv("payload", static_cast<uint64_t>(c.payload))
        .kv("iovecs", static_cast<uint64_t>(c.sizes.size()));
    j.kv("batch", f.batch).kv("call", f.call).kv("send_threads", f.send_threads).kv("recv_threads", f.recv_threads);
    j.kv("conns", c.conns)
        .kv("read_bytes", f.read_bytes)
        .kv("rcvlowat", f.rcvlowat)
        .kv("recv_wait", f.recv_wait)
        .kv("nodelay", c.nodelay);
    j.kv("count_per_thread", f.count).kv("send_cpus", f.send_cpus).kv("recv_cpus", f.recv_cpus);
    j.kv("sndbuf_requested", f.sndbuf).kv("rcvbuf_requested", f.rcvbuf);
    j.kv("sndbuf_kernel", tx_fds.empty() ? 0 : buffer_of(tx_fds[0], SO_SNDBUF));
    j.kv("rcvbuf_kernel", rx_fds.empty() ? 0 : buffer_of(rx_fds[0], SO_RCVBUF));
    j.end();
    j.kv("window_s", w);
    j.begin("send").kv("calls", tx_c).kv("bytes", tx_b).kv("partial", tx_p);
    j.begin_array("threads");
    for (const tx_stat& s : txs) {
        j.begin().kv("calls", get(s.calls)).kv("bytes", get(s.bytes)).kv("partial", get(s.partial)).kv("errors", get(s.errors));
        j.kv("error", s.error).end();
    }
    j.end_array();
    j.end();
    j.begin("recv").kv("reads", rx_r).kv("empty_reads", rx_e).kv("bytes", rx_b);
    j.begin_array("threads");
    for (const rx_stat& s : rxs) {
        j.begin()
            .kv("reads", get(s.reads))
            .kv("empty_reads", get(s.empty_reads))
            .kv("bytes", get(s.bytes))
            .kv("errors", get(s.errors));
        j.kv("error", s.error).end();
    }
    j.end_array();
    j.end();
    j.kv("lost", tx_b >= rx_b ? tx_b - rx_b : 0);
    j.begin("window").kv("send_bytes", win_tx).kv("send_calls", s1.tx_calls - s0.tx_calls).kv("recv_bytes", win_rx);
    j.kv("recv_reads", s1.rx_reads - s0.rx_reads).kv("recv_empty_reads", s1.rx_empty - s0.rx_empty).end();
    j.begin("rates");
    j.kv("send_messages_per_s", w > 0 ? static_cast<double>(win_tx) / psize / w : 0.0);
    j.kv("recv_messages_per_s", w > 0 ? static_cast<double>(win_rx) / psize / w : 0.0);
    j.kv("send_payload_gbytes_per_s", w > 0 ? static_cast<double>(win_tx) / w / 1e9 : 0.0);
    j.kv("recv_payload_gbytes_per_s", w > 0 ? static_cast<double>(win_rx) / w / 1e9 : 0.0);
    j.kv("send_bytes_per_call",
         s1.tx_calls > s0.tx_calls ? static_cast<double>(win_tx) / static_cast<double>(s1.tx_calls - s0.tx_calls) : 0.0);
    j.kv("recv_bytes_per_read",
         s1.rx_reads > s0.rx_reads ? static_cast<double>(win_rx) / static_cast<double>(s1.rx_reads - s0.rx_reads) : 0.0);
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
            fprintf(stderr, "raw_tcp: %s\n", s.error.c_str());
            return 1;
        }
    }
    for (const rx_stat& s : rxs) {
        if (!s.error.empty()) {
            fprintf(stderr, "raw_tcp: %s\n", s.error.c_str());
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
    CLI::App app{
        "raw_tcp: raw TCP over the loopback with writev/sendmsg and no framing; a busy loop over a pool, counters only"
    };
    flags f;
    app.add_option("--iov", f.iov, "Sizes of the 1 to 3 iovecs of a message, comma separated")->capture_default_str();
    app.add_option("--batch",
                   f.batch,
                   "Messages per writev/sendmsg call, iovecs in all at most 1024 (0: 512, or as many as that allows)")
        ->capture_default_str();
    app.add_option("--send-threads", f.send_threads, "Sender threads")->capture_default_str();
    app.add_option("--recv-threads", f.recv_threads, "Receiver threads")->capture_default_str();
    app.add_option("--conns", f.conns, "Connections (default: the smaller of the thread counts)");
    app.add_option("--call", f.call, "writev or sendmsg")->capture_default_str();
    app.add_option("--sndbuf", f.sndbuf, "SO_SNDBUF requested (0: the default)")
        ->transform(CLI::AsSizeValue(false))
        ->capture_default_str();
    app.add_option("--rcvbuf", f.rcvbuf, "SO_RCVBUF requested (0: the default)")
        ->transform(CLI::AsSizeValue(false))
        ->capture_default_str();
    app.add_option("--nodelay", f.nodelay, "TCP_NODELAY: on or off")->capture_default_str();
    app.add_option(
           "--rcvlowat", f.rcvlowat, "SO_RCVLOWAT of the receiving sockets: a read waits for this many bytes (0: not set)")
        ->transform(CLI::AsSizeValue(false));
    app.add_option("--read-bytes", f.read_bytes, "Bytes asked of every read")
        ->transform(CLI::AsSizeValue(false))
        ->capture_default_str();
    app.add_option("--recv-wait", f.recv_wait, "spin (non-blocking loop) or wait (blocking)")->capture_default_str();
    app.add_option("--send-cpus", f.send_cpus, "CPU list for the sender threads (cyclic); empty: not pinned");
    app.add_option("--recv-cpus", f.recv_cpus, "CPU list for the receiver threads (cyclic); empty: not pinned");
    app.add_option("--count", f.count, "Messages per sender thread, then stop (0: a window of --duration)");
    app.add_option("--duration", f.duration, "The window, when --count is 0")->capture_default_str();
    app.add_option("--warmup", f.warmup, "Before the window")->capture_default_str();
    app.add_option("--json", f.json, "The document goes to this file (default: the standard output)");
    CLI11_PARSE(app, argc, argv);
    try {
        if (f.batch == 0) {
            f.batch = static_cast<int>(std::min<size_t>(512, 1024 / raw::parse_sizes(f.iov, 3).size()));
        }
        return run(f);
    } catch (const std::exception& e) {
        fprintf(stderr, "raw_tcp: %s\n", e.what());
        return 2;
    }
}
