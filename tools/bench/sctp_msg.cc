// sctp_msg: messages over SCTP, one association (one-to-one style socket) per pair of peers, one-way (uni) or request/response
// (reqresp, --outstanding requests open). A baseline for MDP beside tcp_framed and udp_mmsg: the transport keeps the message
// boundaries, delivers every message reliably and (inside one stream) in order, so there is no framing of our own: a message is
// one sendmsg() and arrives whole (a message larger than a read buffer comes in pieces, the last carrying MSG_EOR). It speaks
// the test payload of src/peer and writes the summary, statistics, series and verdicts of mdp_peer. At the end the receiver
// reports how many messages it got (one more message), as the other baselines do.
//
// --batch is the number of messages of one sendmmsg()/recvmmsg() call (1: one call per message), --bufsize the bytes of each
// receive buffer (a larger message is put together from pieces), --sndbuf and --rcvbuf the socket buffers (4 MiB by default:
// at the kernel's own the receiver drops and the sender waits out a retransmission timer of a second, which no run of a
// throughput can stand), --nodelay is SCTP_NODELAY (off by default: the stack bundles chunks into packets). The kernel's
// implementation, the header of lksctp-tools, no library.

#include "bench_common.h"

#include "cpu.h"

#include <CLI/CLI.hpp>

#include <arpa/inet.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <netinet/sctp.h>
#include <poll.h>
#include <sys/socket.h>
#include <sys/uio.h>
#include <unistd.h>

#include <algorithm>
#include <cerrno>
#include <csignal>
#include <cstring>
#include <deque>
#include <memory>

namespace {

using bench::now_ns;

volatile std::sig_atomic_t g_interrupted = 0;
void on_signal(int)
{
    g_interrupted = 1;
}

struct sctp_flags
{
    uint64_t bufsize = 64 * 1024;
    int batch = 32;
    uint64_t batch_bytes = 1 << 20; // a batch is sent when it holds this many bytes (0: only --batch counts)
    bool nodelay = false;
    uint64_t sndbuf = 4 << 20, rcvbuf = 4 << 20;
};

sockaddr_in resolve(const std::string& host, const std::string& port)
{
    sockaddr_in a{};
    a.sin_family = AF_INET;
    a.sin_port = htons(static_cast<uint16_t>(std::stoi(port)));
    if (inet_pton(AF_INET, host.c_str(), &a.sin_addr) != 1) {
        throw std::invalid_argument("not an IPv4 address: " + host);
    }
    return a;
}

std::string endpoint_text(const sockaddr_in& a)
{
    char ip[INET_ADDRSTRLEN] = "?";
    inet_ntop(AF_INET, &a.sin_addr, ip, sizeof(ip));
    return std::string(ip) + ":" + std::to_string(ntohs(a.sin_port));
}

struct frame
{
    std::unique_ptr<std::byte[]> mem; // the message
    size_t cap = 0;
    uint32_t len = 0;
    bool report = false;
};

struct connection
{
    int fd = -1;
    uint64_t id = 0;
    std::deque<frame> tx;
    size_t queued = 0; // bytes of the messages in tx
    // a message being put together from pieces
    std::unique_ptr<std::byte[]> msg;
    size_t msg_cap = 0, msg_have = 0;
    bool eof = false;
    bool eos_seen = false;
    uint32_t peer_src = 0;
    uint64_t resp_seq = 0; // the responses sent on this connection: each requester's verifier expects its own stream
};

class sctp_baseline
{
public:
    sctp_baseline(const bench::options& o, const sctp_flags& f) : o_(o), f_(f), acc_(o, "sctp_msg")
    {
        if (f_.batch < 1 || f_.batch > 1024) {
            throw std::invalid_argument("--batch from 1 to 1024");
        }
        if (f_.bufsize < 64 || f_.bufsize > 16 * 1024 * 1024) {
            throw std::invalid_argument("--bufsize from 64 B to 16 MiB");
        }
        rbuf_.reset(new std::byte[f_.bufsize * static_cast<size_t>(f_.batch)]);
        rx_mm_.resize(static_cast<size_t>(f_.batch));
        rx_iov_.resize(static_cast<size_t>(f_.batch));
        tx_mm_.resize(static_cast<size_t>(f_.batch));
        tx_iov_.resize(static_cast<size_t>(f_.batch));
        if (!o_.cpu.empty()) {
            peer::pin_this_thread(o_.cpu);
        }
    }

    ~sctp_baseline()
    {
        for (auto& c : conns_) {
            if (c->fd >= 0) {
                close(c->fd);
            }
        }
        if (listen_fd_ >= 0) {
            close(listen_fd_);
        }
    }

    int run();

private:
    void fail(const std::string& what)
    {
        if (errors_.find(what) == std::string::npos) {
            errors_ += (errors_.empty() ? "" : "; ") + what;
        }
        stop_ = true;
    }

    int make_socket()
    {
        int fd = socket(AF_INET, SOCK_STREAM, IPPROTO_SCTP);
        if (fd < 0) {
            throw std::runtime_error(std::string("socket(SCTP): ") + strerror(errno) + " (is the sctp module available?)");
        }
        tune(fd);
        return fd;
    }

    void tune(int fd)
    {
        const int nd = f_.nodelay ? 1 : 0;
        setsockopt(fd, IPPROTO_SCTP, SCTP_NODELAY, &nd, sizeof(nd));
        if (f_.sndbuf) {
            int v = static_cast<int>(f_.sndbuf);
            setsockopt(fd, SOL_SOCKET, SO_SNDBUF, &v, sizeof(v));
        }
        if (f_.rcvbuf) {
            int v = static_cast<int>(f_.rcvbuf);
            setsockopt(fd, SOL_SOCKET, SO_RCVBUF, &v, sizeof(v));
        }
    }

    void read_socket_sizes(int fd)
    {
        int rcv = 0, snd = 0;
        socklen_t l = sizeof(int);
        getsockopt(fd, SOL_SOCKET, SO_RCVBUF, &rcv, &l);
        getsockopt(fd, SOL_SOCKET, SO_SNDBUF, &snd, &l);
        acc_.set_socket(static_cast<uint64_t>(rcv) / 2, static_cast<uint64_t>(snd) / 2, 0);
    }

    frame make_frame(size_t len)
    {
        frame fr;
        if (!pool_.empty() && pool_.back().second >= len) {
            fr.mem = std::move(pool_.back().first);
            fr.cap = pool_.back().second;
            pool_.pop_back();
        } else {
            fr.mem.reset(new std::byte[len]);
            fr.cap = len;
        }
        fr.len = static_cast<uint32_t>(len);
        return fr;
    }

    void queue_message(connection& c, frame&& fr)
    {
        c.queued += fr.len;
        c.tx.push_back(std::move(fr));
    }

    void queue_report(connection& c, const bench::report& r)
    {
        frame fr = make_frame(bench::report_body_size);
        bench::put_report(std::span<std::byte>(fr.mem.get(), bench::report_body_size), r);
        fr.report = true;
        queue_message(c, std::move(fr));
    }

    bool batch_full(const connection& c) const
    {
        return c.tx.size() >= static_cast<size_t>(f_.batch) || (f_.batch_bytes > 0 && c.queued >= f_.batch_bytes);
    }

    // Sends up to one batch of messages; returns false when nothing could be sent (the socket is full).
    bool write_some(connection& c)
    {
        if (c.tx.empty() || c.fd < 0) {
            return false;
        }
        const size_t n = std::min<size_t>(c.tx.size(), static_cast<size_t>(f_.batch));
        for (size_t i = 0; i < n; i++) {
            tx_iov_[i] = { c.tx[i].mem.get(), c.tx[i].len };
            tx_mm_[i] = {};
            tx_mm_[i].msg_hdr.msg_iov = &tx_iov_[i];
            tx_mm_[i].msg_hdr.msg_iovlen = 1;
        }
        int r = sendmmsg(c.fd, tx_mm_.data(), static_cast<unsigned>(n), MSG_DONTWAIT);
        if (r < 0) {
            if (errno == EMSGSIZE) {
                fail("sendmmsg: a message does not fit the association's send buffer (--sndbuf)");
            } else if (errno != EAGAIN && errno != EINTR && errno != ENOBUFS) {
                fail(std::string("sendmmsg: ") + strerror(errno));
            }
            return false;
        }
        if (r == 0) {
            return false;
        }
        acc_.io_send(1, 0);
        for (int i = 0; i < r; i++) {
            frame& fr = c.tx.front();
            if (fr.report) {
                acc_.wire_tx_report(fr.len);
            } else {
                acc_.wire_tx_data(fr.len);
            }
            c.queued -= fr.len;
            if (pool_.size() < 4096) {
                pool_.emplace_back(std::move(fr.mem), fr.cap);
            }
            c.tx.pop_front();
        }
        return true;
    }

    // Takes what has arrived on `c` (one recvmmsg of at most --batch messages); the messages taken or pieces of them.
    int read_some(connection& c)
    {
        const size_t cnt = static_cast<size_t>(f_.batch);
        for (size_t i = 0; i < cnt; i++) {
            rx_iov_[i] = { rbuf_.get() + i * f_.bufsize, f_.bufsize };
            rx_mm_[i] = {};
            rx_mm_[i].msg_hdr.msg_iov = &rx_iov_[i];
            rx_mm_[i].msg_hdr.msg_iovlen = 1;
        }
        int n = recvmmsg(c.fd, rx_mm_.data(), static_cast<unsigned>(cnt), MSG_DONTWAIT, nullptr);
        if (n < 0) {
            if (errno != EAGAIN && errno != EINTR) {
                fail(std::string("recvmmsg: ") + strerror(errno));
            }
            return 0;
        }
        if (n == 0) {
            c.eof = true;
            return 0;
        }
        acc_.io_recv(1, 0);
        for (int i = 0; i < n && !stop_; i++) {
            const size_t k = static_cast<size_t>(i);
            if (rx_mm_[k].msg_len == 0) {
                c.eof = true; // the peer shut its side down: a read that returns nothing (a message is never empty)
                break;
            }
            piece(c, rbuf_.get() + k * f_.bufsize, rx_mm_[k].msg_len, (rx_mm_[k].msg_hdr.msg_flags & MSG_EOR) != 0);
        }
        return n;
    }

    // A message, or a piece of one (the last piece carries MSG_EOR).
    void piece(connection& c, const std::byte* p, size_t n, bool end)
    {
        if (c.msg_have == 0 && end) {
            deliver(c, std::span<const std::byte>(p, n)); // the whole message is in the receive buffer
            return;
        }
        if (c.msg_cap < c.msg_have + n) {
            auto bigger = std::make_unique<std::byte[]>(std::max<size_t>(c.msg_have + n, c.msg_cap * 2));
            if (c.msg_have > 0) {
                std::memcpy(bigger.get(), c.msg.get(), c.msg_have);
            }
            c.msg = std::move(bigger);
            c.msg_cap = std::max<size_t>(c.msg_have + n, c.msg_cap * 2);
        }
        std::memcpy(c.msg.get() + c.msg_have, p, n);
        c.msg_have += n;
        if (end) {
            deliver(c, std::span<const std::byte>(c.msg.get(), c.msg_have));
            c.msg_have = 0;
        }
    }

    void deliver(connection& c, std::span<const std::byte> msg)
    {
        bench::report rep;
        if (bench::get_report(msg, rep)) {
            acc_.wire_rx_report(msg.size());
            acc_.apply_report(rep, c.id);
            return;
        }
        acc_.wire_rx_data(msg.size());
        auto r = acc_.received(c.id, msg);
        if (r.v != peer::verdict::ok && r.v != peer::verdict::control) {
            return;
        }
        c.peer_src = r.h.src;
        if (r.v == peer::verdict::control) {
            c.eos_seen = true;
            queue_report(c, acc_.make_report(r.h.src, 0));
            return;
        }
        if (r.h.k == payload::kind::response) {
            responder_src_ = r.h.src;
            if (open_ > 0) {
                open_--;
            } else {
                acc_.late_response();
            }
        } else if (r.h.k == payload::kind::request && o_.responder()) {
            acc_.spend_work();
            frame fr = make_frame(msg.size());
            acc_.build(
                std::span<std::byte>(fr.mem.get(), msg.size()), payload::kind::response, ++c.resp_seq, r.h.seq, r.h.send_ts);
            acc_.sent_response(msg.size());
            queue_message(c, std::move(fr));
        }
    }

    void tick() { acc_.tick(now_ns()); }

    // Waits up to `timeout_ms` for the associations; reads, writes and accepts what is ready.
    void service(int timeout_ms)
    {
        pollfd p[65];
        size_t n = 0;
        std::vector<connection*> who;
        if (listen_fd_ >= 0) {
            p[n++] = { listen_fd_, POLLIN, 0 };
            who.push_back(nullptr);
        }
        for (auto& c : conns_) {
            if (c->fd < 0 || n >= 65) {
                continue;
            }
            p[n++] = { c->fd, static_cast<short>(POLLIN | (c->tx.empty() ? 0 : POLLOUT)), 0 };
            who.push_back(c.get());
        }
        if (n == 0) {
            return;
        }
        if (poll(p, n, timeout_ms) <= 0) {
            return;
        }
        for (size_t i = 0; i < n && !stop_; i++) {
            if (who[i] == nullptr) {
                if (p[i].revents & POLLIN) {
                    accept_one();
                }
                continue;
            }
            connection& c = *who[i];
            if (p[i].revents & (POLLERR | POLLNVAL)) {
                c.eof = true;
                if (!(c.eos_seen || o_.sends())) {
                    fail("association error");
                }
                continue;
            }
            if (p[i].revents & POLLOUT) {
                write_some(c);
            }
            if (p[i].revents & (POLLIN | POLLHUP)) {
                for (int k = 0; k < 8 && !c.eof && !stop_; k++) {
                    if (read_some(c) == 0) {
                        break;
                    }
                }
            }
            if (!c.tx.empty() && !stop_) {
                write_some(c); // answers and reports go out at once
            }
        }
    }

    void accept_one()
    {
        sockaddr_in a{};
        socklen_t l = sizeof(a);
        int fd = accept4(listen_fd_, reinterpret_cast<sockaddr*>(&a), &l, SOCK_NONBLOCK);
        if (fd < 0) {
            return;
        }
        tune(fd);
        read_socket_sizes(fd);
        auto c = std::make_unique<connection>();
        c->fd = fd;
        c->id = ++conn_id_;
        conns_.push_back(std::move(c));
    }

    int run_sender();
    int run_receiver();
    int end(bool drained);

    bench::options o_;
    sctp_flags f_;
    bench::account acc_;
    int listen_fd_ = -1;
    std::vector<std::unique_ptr<connection>> conns_;
    uint64_t conn_id_ = 0;
    std::unique_ptr<std::byte[]> rbuf_;
    std::vector<mmsghdr> rx_mm_, tx_mm_;
    std::vector<iovec> rx_iov_, tx_iov_;
    std::vector<std::pair<std::unique_ptr<std::byte[]>, size_t>> pool_; // buffers of messages sent, for the next ones
    bool stop_ = false;
    std::string errors_;
    uint32_t responder_src_ = 0;
    uint64_t open_ = 0; // requests sent and not answered (SCTP answers in order inside a stream and none is lost)
};

int sctp_baseline::end(bool drained)
{
    bench::finish_info fi;
    fi.drain_completed = drained && errors_.empty();
    fi.transport_quiet = errors_.empty();
    fi.errors = errors_;
    if (acc_.app_sent() > 0 && !acc_.report_applied()) {
        fi.outstanding_at_stop = acc_.app_sent();
    }
    fi.limit_reassembly_bytes = 0;
    char settings[200];
    snprintf(settings,
             sizeof(settings),
             "transport=sctp;bufsize=%llu;batch=%d;batch_bytes=%llu;nodelay=%d;sndbuf=%llu;rcvbuf=%llu",
             static_cast<unsigned long long>(f_.bufsize),
             f_.batch,
             static_cast<unsigned long long>(f_.batch_bytes),
             f_.nodelay,
             static_cast<unsigned long long>(f_.sndbuf),
             static_cast<unsigned long long>(f_.rcvbuf));
    fi.settings = settings;
    return acc_.finish(fi);
}

int sctp_baseline::run_sender()
{
    std::string host, port;
    bench::split_endpoint(o_.dest[0], host, port);
    sockaddr_in to = resolve(host, port);
    int fd = make_socket();
    std::string lhost, lport;
    bench::split_endpoint(o_.listen, lhost, lport);
    sockaddr_in local = resolve(lhost, lport);
    if (bind(fd, reinterpret_cast<sockaddr*>(&local), sizeof(local)) != 0) {
        throw std::runtime_error("bind " + o_.listen + ": " + strerror(errno));
    }
    // the peer may still be starting
    int tries = 0;
    while (connect(fd, reinterpret_cast<sockaddr*>(&to), sizeof(to)) != 0) {
        if ((errno != ECONNREFUSED && errno != EINTR) || ++tries > 200) {
            throw std::runtime_error("connect " + o_.dest[0] + ": " + strerror(errno));
        }
        close(fd);
        fd = make_socket();
        if (bind(fd, reinterpret_cast<sockaddr*>(&local), sizeof(local)) != 0) {
            throw std::runtime_error("bind " + o_.listen + ": " + strerror(errno));
        }
        usleep(25'000);
    }
    socklen_t l = sizeof(local);
    getsockname(fd, reinterpret_cast<sockaddr*>(&local), &l);
    int fl = fcntl(fd, F_GETFL);
    fcntl(fd, F_SETFL, fl | O_NONBLOCK);
    acc_.set_listen(endpoint_text(local));
    acc_.set_id(o_.id ? o_.id : ntohs(local.sin_port));
    read_socket_sizes(fd);
    auto c = std::make_unique<connection>();
    c->fd = fd;
    c->id = ++conn_id_;
    connection& conn = *c;
    conns_.push_back(std::move(c));

    const int64_t start = now_ns();
    acc_.begin();
    const uint64_t size = acc_.size();
    const bool reqresp = o_.requester();
    uint64_t seq = 0;
    const double interval_ns = o_.rate > 0 ? 1e9 / o_.rate : 0;
    int64_t next_due = start;
    while (!stop_ && !g_interrupted && !conn.eof) {
        const int64_t now = now_ns();
        tick();
        const bool gen_over =
            (o_.count > 0 && seq >= static_cast<uint64_t>(o_.count)) || (o_.duration_ns > 0 && now - start >= o_.duration_ns);
        if (gen_over) {
            break;
        }
        // fill a batch
        size_t added = 0;
        while (!batch_full(conn) && (!reqresp || open_ < o_.outstanding) && !stop_) {
            if (o_.count > 0 && seq >= static_cast<uint64_t>(o_.count)) {
                break;
            }
            if (interval_ns > 0 && now_ns() < next_due) {
                break;
            }
            frame fr = make_frame(size);
            const uint64_t id = ++seq;
            acc_.build(
                std::span<std::byte>(fr.mem.get(), size), reqresp ? payload::kind::request : payload::kind::data, id, 0, 0);
            acc_.sent_load(size, reqresp);
            acc_.progress_made(now);
            if (reqresp) {
                open_++;
            }
            queue_message(conn, std::move(fr));
            added++;
            if (interval_ns > 0) {
                next_due = start + static_cast<int64_t>(static_cast<double>(seq) * interval_ns);
            }
        }
        const bool more = !gen_over && (!reqresp || open_ < o_.outstanding);
        if (!conn.tx.empty() && (batch_full(conn) || !more || added == 0)) {
            write_some(conn);
        }
        // wait: for room to write, for answers, or for the next deadline
        int wait = 0;
        if (!conn.tx.empty()) {
            wait = 1;
        } else if (reqresp && open_ >= o_.outstanding) {
            wait = 5;
        } else if (interval_ns > 0 && now_ns() < next_due) {
            wait = static_cast<int>(std::max<int64_t>(0, (next_due - now_ns()) / 1'000'000));
        }
        if (reqresp || wait > 0 || !conn.tx.empty()) {
            service(wait);
        }
    }
    // drain: what is queued, the answers owed, the end marker, the reports
    const int64_t drain_end = now_ns() + o_.drain_timeout_ns;
    auto flush_all = [&] {
        while (!conn.tx.empty() && !stop_ && now_ns() < drain_end && !conn.eof) {
            service(1);
            write_some(conn);
        }
    };
    flush_all();
    acc_.generation_ended();
    while (reqresp && open_ > 0 && !stop_ && now_ns() < drain_end && !conn.eof && !g_interrupted) {
        tick();
        service(5);
    }
    {
        frame fr = make_frame(payload::header_size);
        acc_.build(std::span<std::byte>(fr.mem.get(), payload::header_size), payload::kind::eos, 0, acc_.load_sent(), 0);
        acc_.sent_eos();
        queue_message(conn, std::move(fr));
        if (reqresp && responder_src_ != 0) {
            queue_report(conn, acc_.make_report(responder_src_, 1)); // what the responder is owed: its responses
        }
    }
    flush_all();
    while (!stop_ && !acc_.report_applied() && !conn.eof && now_ns() < drain_end && !g_interrupted) {
        tick();
        service(5);
    }
    shutdown(conn.fd, SHUT_WR);
    return end(acc_.report_applied() && open_ == 0);
}

int sctp_baseline::run_receiver()
{
    std::string host, port;
    bench::split_endpoint(o_.listen, host, port);
    sockaddr_in local = resolve(host, port);
    listen_fd_ = make_socket();
    int one = 1;
    setsockopt(listen_fd_, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
    if (bind(listen_fd_, reinterpret_cast<sockaddr*>(&local), sizeof(local)) != 0 || listen(listen_fd_, 128) != 0) {
        throw std::runtime_error("listen " + o_.listen + ": " + strerror(errno));
    }
    int fl = fcntl(listen_fd_, F_GETFL);
    fcntl(listen_fd_, F_SETFL, fl | O_NONBLOCK);
    socklen_t l = sizeof(local);
    getsockname(listen_fd_, reinterpret_cast<sockaddr*>(&local), &l);
    acc_.set_listen(endpoint_text(local));
    acc_.set_id(o_.id ? o_.id : ntohs(local.sin_port));
    read_socket_sizes(listen_fd_);
    if (!o_.quiet) {
        printf("sctp_msg listening on %s\n", endpoint_text(local).c_str());
        fflush(stdout);
    }
    acc_.begin();
    const int64_t start = now_ns();
    int64_t done_at = 0;
    while (!stop_ && !g_interrupted) {
        tick();
        service(5);
        const int64_t t = now_ns();
        if (o_.duration_ns > 0 && t - start >= o_.duration_ns) {
            break;
        }
        if (o_.expect_sources > 0) {
            const bool all_closed =
                !conns_.empty() && std::all_of(conns_.begin(), conns_.end(), [](const auto& c) { return c->eof; });
            if (acc_.sources_complete() && all_closed) {
                break;
            }
            if (acc_.sources_complete() && done_at == 0) {
                done_at = t;
            }
            if (done_at > 0 && t - done_at > o_.drain_timeout_ns) {
                break; // the sender did not close
            }
            if (conns_.empty() && t - start > o_.drain_timeout_ns + o_.duration_ns) {
                break; // nobody came
            }
        }
    }
    for (auto& c : conns_) {
        while (!c->tx.empty() && write_some(*c)) {
        }
    }
    const bool drained = (o_.expect_sources == 0 || acc_.sources_complete()) && (acc_.app_sent() == 0 || acc_.report_applied());
    return end(drained);
}

int sctp_baseline::run()
{
    signal(SIGINT, on_signal);
    signal(SIGTERM, on_signal);
    signal(SIGPIPE, SIG_IGN);
    return o_.sends() ? run_sender() : run_receiver();
}

} // namespace

int main(int argc, char** argv)
{
    CLI::App app{ "sctp_msg: messages over SCTP, one association per pair, one-way or request/response" };
    bench::options o;
    o.tool = "sctp_msg";
    sctp_flags f;
    bench::add_common_options(app, o);
    app.add_option("--bufsize", f.bufsize, "Bytes of each receive buffer (64 B to 16 MiB); a larger message comes in pieces")
        ->transform(CLI::AsSizeValue(false))
        ->capture_default_str();
    app.add_option("--batch", f.batch, "Messages per sendmmsg()/recvmmsg() call (1: one call per message)")
        ->capture_default_str();
    app.add_option("--batch-bytes", f.batch_bytes, "Bytes a batch may hold before it is sent (0: only --batch counts)")
        ->transform(CLI::AsSizeValue(false))
        ->capture_default_str();
    app.add_option("--nodelay", f.nodelay, "SCTP_NODELAY")->capture_default_str();
    app.add_option("--sndbuf", f.sndbuf, "SO_SNDBUF requested (0: the kernel's)")->transform(CLI::AsSizeValue(false));
    app.add_option("--rcvbuf", f.rcvbuf, "SO_RCVBUF requested (0: the kernel's)")->transform(CLI::AsSizeValue(false));
    CLI11_PARSE(app, argc, argv);
    try {
        bench::finalize(o);
        sctp_baseline b(o, f);
        return b.run();
    } catch (const std::exception& e) {
        fprintf(stderr, "sctp_msg: %s\n", e.what());
        return 2;
    }
}
