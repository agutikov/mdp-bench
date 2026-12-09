// mdp_calls: what the calls of the library cost, through its public headers only (docs/raw-programs.md).
//
// The traffic run (the default): two processes, one mdp::context each, 1 KiB messages one way over the loopback with
// --window messages not yet completed. The sender writes the message's id into the first 8 bytes and learns how each ended;
// the receiver reads them and records them in a ledger, so a run is good only when every message sent arrived exactly once.
// Which calls are used is chosen: --send (one send() a message, send_batch(), send() to a list of peers, or claim() and
// commit() of mdp/batch.h, where the id is all the application writes of a slot, or claim_message() and commit_message() for
// a message of several blocks, of which the application writes the id into the first block), --done (events waited for or
// polled, message_state() / message_states() asked, or completed() of the batch sender), --recv (receive() waited for, polled
// or one message a call, or take() and release(), a message of several blocks being read in place or linearize()d into the
// application's memory). --size is the message size (default 1 KiB), --block the block_size of both contexts.
// Reported: messages a second, calls a message, the CPU time of every thread of both processes for a message, read in
// the window, and what the run repaired (datagrams sent again, messages dropped at a full delivery queue), counted over
// the whole run. --drop loses datagrams on purpose, --consume-ns makes the receiving application slow. Pin the whole run
// with taskset; the threads are not pinned here.
//
// --idle: every member function of mdp::context and of the classes of mdp/batch.h that is not the data path, timed one
// call at a time on a context with one connected peer and no traffic.

#include "delivery_ledger.h"
#include "raw_common.h"

#include "mdp/batch.h"
#include "mdp/context.h"

#include <CLI/CLI.hpp>

#include <poll.h>
#include <sys/prctl.h>
#include <sys/wait.h>
#include <unistd.h>

#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <functional>
#include <map>
#include <memory>
#include <optional>
#include <span>
#include <string>
#include <thread>
#include <vector>

namespace {

constexpr size_t message_bytes = 1024;
constexpr size_t batch_size = 62; // messages of one send_batch() and ids of one message_states()
constexpr uint64_t ledger_ids = uint64_t{ 1 } << 28U;

uint64_t now()
{
    return static_cast<uint64_t>(raw::now_ns());
}

struct options
{
    std::string send = "one";         // one | batch | list | claim | claim-message
    std::string done = "events-wait"; // events-wait | events-poll | state | states | completed
    std::string recv = "wait";        // wait | poll | one | take | take-linearize
    uint64_t size = message_bytes;    // of a message
    uint64_t block = 0;               // block_size of both contexts (0: the library's)
    std::string config;               // keys of both contexts
    bool filter = false;              // a packet filter that lets everything through
    uint64_t drop = 0;                // the receiver's filter drops every Nth data datagram
    uint64_t consume_ns = 0;          // the receiving application spends this long on every message
    unsigned snapshot_ms = 0;         // both applications also call stats_snapshot() this often
    uint64_t window = 4096;
    uint64_t count = 0;
    std::string duration = "3s", warmup = "1s";
    bool idle = false;
    std::string json;
};

mdp::config make_config(const options& o, bool receiver)
{
    std::string keys = "log_level=error";
    if (o.block != 0) {
        keys += ";block_size=" + std::to_string(o.block);
    }
    if (!o.config.empty()) {
        keys += ";" + o.config;
    }
    mdp::config cfg = mdp::config::from_string(keys);
    cfg.listen = mdp::resolve("127.0.0.1", "0");
    if (o.filter) {
        cfg.filter = [](mdp::filter_direction, const mdp::endpoint&, std::span<const std::byte>) {
            return mdp::filter_verdict{};
        };
    }
    if (o.drop != 0 && receiver) {
        auto seen = std::make_shared<std::atomic<uint64_t>>(0);
        cfg.filter = [seen, every = o.drop, full = std::min<size_t>(o.size, message_bytes)](
                         mdp::filter_direction d, const mdp::endpoint&, std::span<const std::byte> datagram) {
            mdp::filter_verdict v;
            v.drop = d == mdp::filter_direction::rx && datagram.size() >= full && seen->fetch_add(1) % every == every - 1;
            return v;
        };
    }
    return cfg;
}

// The datagrams of the run sent again before their timer; a library without such a counter has sent none so.
template<class Counters>
uint64_t resent_early(const Counters& c)
{
    if constexpr (requires { c.tx_decided_early_retransmission_packets; }) {
        return c.tx_decided_early_retransmission_packets;
    } else {
        return 0;
    }
}

// ---- the CPU time of the threads ---------------------------------------------------------------------------------------

// Nanoseconds on a CPU of every thread of this process, by thread name (/proc/self/task/*/schedstat).
std::map<std::string, uint64_t> thread_times()
{
    std::map<std::string, uint64_t> out;
    for (const auto& task : std::filesystem::directory_iterator("/proc/self/task")) {
        std::ifstream comm(task.path() / "comm"), stat(task.path() / "schedstat");
        std::string thread;
        uint64_t on_cpu = 0;
        if (std::getline(comm, thread) && (stat >> on_cpu) && thread != "sampler") {
            out[thread] += on_cpu;
        }
    }
    return out;
}

struct window_reading
{
    std::map<std::string, uint64_t> cpu;
    uint64_t messages = 0;
    std::map<std::string, uint64_t> calls;
};

// The calls the application made, by function.
struct call_counts
{
    std::atomic<uint64_t> send{ 0 }, poll_events{ 0 }, message_state{ 0 }, message_states{ 0 }, receive{ 0 },
        stats_snapshot{ 0 }, claim{ 0 }, commit{ 0 }, completed{ 0 }, take{ 0 }, release{ 0 }, claim_message{ 0 },
        commit_message{ 0 }, linearize{ 0 };
    [[nodiscard]] std::map<std::string, uint64_t> read() const
    {
        return { { "send", raw::get(send) },
                 { "poll_events", raw::get(poll_events) },
                 { "message_state", raw::get(message_state) },
                 { "message_states", raw::get(message_states) },
                 { "receive", raw::get(receive) },
                 { "stats_snapshot", raw::get(stats_snapshot) },
                 { "claim", raw::get(claim) },
                 { "commit", raw::get(commit) },
                 { "completed", raw::get(completed) },
                 { "take", raw::get(take) },
                 { "release", raw::get(release) },
                 { "claim_message", raw::get(claim_message) },
                 { "commit_message", raw::get(commit_message) },
                 { "linearize", raw::get(linearize) } };
    }
};

// Reads the CPU times and counters at t0 and again at t1 (CLOCK_MONOTONIC nanoseconds).
class sampler
{
public:
    sampler(int64_t t0, int64_t t1, std::function<uint64_t()> messages, const call_counts& calls) :
        thread_([this, t0, t1, messages = std::move(messages), &calls] {
            prctl(PR_SET_NAME, "sampler");
            const auto read = [&](int64_t at) {
                while (raw::now_ns() < at) {
                    std::this_thread::sleep_for(std::chrono::microseconds(500));
                }
                return window_reading{ .cpu = thread_times(), .messages = messages(), .calls = calls.read() };
            };
            first_ = read(t0);
            second_ = read(t1);
        })
    {
    }

    // What happened between the two readings, after both were taken.
    window_reading difference()
    {
        thread_.join();
        window_reading d;
        d.messages = second_.messages - first_.messages;
        for (const auto& [k, v] : second_.cpu) {
            d.cpu[k] = v - first_.cpu[k];
        }
        for (const auto& [k, v] : second_.calls) {
            d.calls[k] = v - first_.calls[k];
        }
        return d;
    }

private:
    window_reading first_, second_;
    std::thread thread_;
};

// ---- the pipes between the two processes -------------------------------------------------------------------------------

void put(int fd, const std::string& line)
{
    const std::string s = line + "\n";
    if (write(fd, s.data(), s.size()) != static_cast<ssize_t>(s.size())) {
        throw std::runtime_error("the pipe to the other process");
    }
}

class line_reader
{
public:
    explicit line_reader(int fd) : fd_(fd) {}

    // One line, waiting for it at most `timeout_ms` (0: only what is there). False when there is none.
    bool get(std::string& line, int timeout_ms)
    {
        while (true) {
            const size_t end = held_.find('\n');
            if (end != std::string::npos) {
                line = held_.substr(0, end);
                held_.erase(0, end + 1);
                return true;
            }
            pollfd p{ fd_, POLLIN, 0 };
            if (poll(&p, 1, timeout_ms) <= 0) {
                return false;
            }
            std::array<char, 512> buf{};
            const ssize_t n = read(fd_, buf.data(), buf.size());
            if (n <= 0) {
                return false;
            }
            held_.append(buf.data(), static_cast<size_t>(n));
        }
    }

    std::string need()
    {
        std::string line;
        if (!get(line, 60'000)) {
            throw std::runtime_error("the other process says nothing");
        }
        return line;
    }

private:
    int fd_;
    std::string held_;
};

std::string readings_line(const window_reading& d)
{
    std::string s = std::to_string(d.messages);
    for (const auto& [k, v] : d.cpu) {
        s += " cpu:" + k + "=" + std::to_string(v);
    }
    for (const auto& [k, v] : d.calls) {
        s += " calls:" + k + "=" + std::to_string(v);
    }
    return s;
}

window_reading parse_readings(const std::string& line)
{
    window_reading d;
    size_t at = line.find(' ');
    d.messages = std::stoull(line.substr(0, at));
    while (at != std::string::npos) {
        const size_t next = line.find(' ', at + 1);
        const std::string word = line.substr(at + 1, next == std::string::npos ? next : next - at - 1);
        const size_t colon = word.find(':'), eq = word.find('=');
        const std::string name = word.substr(colon + 1, eq - colon - 1);
        (word.starts_with("cpu:") ? d.cpu : d.calls)[name] = std::stoull(word.substr(eq + 1));
        at = next;
    }
    return d;
}

// ---- the receiving process ---------------------------------------------------------------------------------------------

void receiver(const options& o, int from_parent, int to_parent)
{
    line_reader in(from_parent);
    mdp::context ctx(make_config(o, true));
    ctx.start();
    put(to_parent, std::to_string(ctx.local_endpoint().port()));
    const std::string window = in.need();
    const int64_t t0 = std::stoll(window), t1 = std::stoll(window.substr(window.find(' ') + 1));

    auto ledger = std::make_unique<raw::delivery_ledger>(ledger_ids);
    call_counts calls;
    std::unique_ptr<sampler> samples;
    if (t0 != 0) {
        samples = std::make_unique<sampler>(t0, t1, [&] { return ledger->first_arrivals(); }, calls);
    }
    const std::chrono::milliseconds wait(o.recv == "poll" ? 0 : 20);
    const size_t most = o.recv == "one" ? 1 : 256;
    std::vector<mdp::received_message> got;
    std::optional<mdp::batch_receiver> views;
    if (o.recv == "take" || o.recv == "take-linearize") {
        views = ctx.open_receiver();
    }
    std::vector<std::byte> own(o.recv == "take-linearize" ? o.size : 0); // the application's memory for linearize()
    uint64_t sent = 0, damaged = 0, turns = 0, next_snapshot = 0;
    bool know_sent = false;
    uint64_t give_up = 0;
    const auto arrived = [&](mdp::msg_id id, std::span<const std::byte> first, uint64_t size) {
        uint64_t stamp = 0;
        if (size == o.size && first.size() >= sizeof(stamp)) {
            std::memcpy(&stamp, first.data(), sizeof(stamp));
        }
        damaged += stamp != id ? 1 : 0;
        ledger->record(stamp);
    };
    const auto work = [&](size_t messages) {
        if (o.consume_ns != 0) {
            for (const uint64_t until = now() + o.consume_ns * messages; now() < until;) {
            }
        }
    };
    while (true) {
        size_t n = 0;
        if (views) {
            const auto taken = views->take(most, wait);
            raw::bump(calls.take, 1);
            n = taken.size();
            for (const auto& v : taken) {
                if (o.recv == "take-linearize") {
                    if (mdp::linearize(v, own) != v.size) {
                        damaged++;
                    }
                    raw::bump(calls.linearize, 1);
                    arrived(v.id, own, v.size);
                } else {
                    // the first block, where the library put it: nothing is copied
                    arrived(v.id, std::span<const std::byte>(v.blocks[0].data, v.blocks[0].size), v.size);
                }
            }
            work(n);
            if (n != 0) {
                views->release(n);
                raw::bump(calls.release, 1);
            }
        } else {
            got.clear();
            ctx.receive(got, most, wait);
            raw::bump(calls.receive, 1);
            n = got.size();
            for (const auto& m : got) {
                arrived(m.id, m.payload.cspan(), m.payload.size());
            }
            work(n);
        }
        // the pipe and the clock are looked at now and then, not at every turn of a polling application
        if (n != 0 && ++turns % 64 != 0) {
            continue;
        }
        if (o.snapshot_ms != 0 && now() >= next_snapshot) {
            (void)ctx.stats_snapshot();
            raw::bump(calls.stats_snapshot, 1);
            next_snapshot = now() + uint64_t{ o.snapshot_ms } * 1'000'000;
        }
        std::string line;
        if (!know_sent && in.get(line, 0)) {
            sent = std::stoull(line);
            know_sent = true;
            give_up = now() + 2'000'000'000;
        }
        if (know_sent && (ledger->first_arrivals() >= sent || now() >= give_up)) {
            break;
        }
    }
    put(to_parent, readings_line(samples ? samples->difference() : window_reading{}));
    put(to_parent,
        std::to_string(ledger->complete(sent) ? 1 : 0) + " " + std::to_string(ledger->first_arrivals()) + " " +
            std::to_string(ledger->missing(sent)) + " " + std::to_string(ledger->repeated()) + " " +
            std::to_string(ledger->foreign()) + " " + std::to_string(damaged));
    const mdp::stats final = ctx.stats_snapshot();
    const mdp::counters c = final.counters;
    put(to_parent,
        std::to_string(c.rx_queue_full) + " " + std::to_string(c.filter_rx_dropped) + " " +
            std::to_string(final.copies.placed_bytes) + " " + std::to_string(final.copies.out_bytes) + " " +
            std::to_string(final.copies.linearized_bytes));
    in.need(); // the sender is done with this process's confirmations
}

// ---- the sending process -----------------------------------------------------------------------------------------------

class application
{
public:
    application(const options& o, mdp::context& ctx, mdp::peer_id peer) :
        o_(o), ctx_(ctx), peer_(peer), payloads_((o.send == "batch" ? batch_size : 1) * o.size, std::byte{ 0 })
    {
        for (size_t i = 0; i < (o.send == "batch" ? batch_size : 1); i++) {
            outgoing_.push_back({ .peers = std::span<const mdp::peer_id>(&peer_, 1), .payload = message(i) });
        }
        if (o.send == "claim" || o.send == "claim-message") {
            slots_ = ctx.open_sender(peer);
        }
    }

    [[nodiscard]] uint64_t sent() const { return next_ - 1; }
    [[nodiscard]] uint64_t outstanding() const { return sent() - completed_; }
    [[nodiscard]] uint64_t completed() const { return completed_; }
    [[nodiscard]] uint64_t not_delivered() const { return not_delivered_; }
    [[nodiscard]] uint64_t refused() const { return refused_; }
    call_counts calls;

    // Sends until `window` messages are not completed, or `last` was sent.
    void fill(uint64_t last)
    {
        while (outstanding() < o_.window && next_ <= last) {
            const uint64_t room = std::min<uint64_t>(o_.window - outstanding(), last - next_ + 1);
            if (o_.send == "claim-message") {
                if (!commit_blocks(std::min<uint64_t>(batch_size, room))) {
                    return;
                }
            } else if (o_.send == "claim") {
                if ((room < batch_size && room != last - next_ + 1) || !commit(std::min<uint64_t>(batch_size, room))) {
                    return;
                }
            } else if (o_.send == "batch") {
                if (room < batch_size && room != last - next_ + 1) {
                    return;
                }
                const size_t n = std::min<uint64_t>(batch_size, room);
                for (size_t i = 0; i < n; i++) {
                    stamp(i, next_ + i);
                }
                const auto results = ctx_.send_batch(std::span<const mdp::outgoing_message>(outgoing_.data(), n));
                raw::bump(calls.send, 1);
                for (const auto& r : results) {
                    if (!accepted(r)) {
                        return;
                    }
                }
            } else {
                stamp(0, next_);
                bool ok = false;
                if (o_.send == "list") {
                    const auto results = ctx_.send(std::span<const mdp::peer_id>(&peer_, 1), message(0));
                    ok = !results.empty() && accepted(results.front());
                } else {
                    ok = accepted(ctx_.send(peer_, message(0)));
                }
                raw::bump(calls.send, 1);
                if (!ok) {
                    return;
                }
            }
        }
    }

    // Learns how messages ended.
    void complete()
    {
        if (o_.done == "completed") {
            const std::chrono::milliseconds wait(outstanding() != 0 ? 20 : 0);
            const size_t n = slots_->completed(ranges_, wait);
            raw::bump(calls.completed, 1);
            for (size_t i = 0; i < n; i++) {
                completed_ += ranges_[i].count;
                not_delivered_ += ranges_[i].outcome != mdp::event_type::delivered ? ranges_[i].count : 0;
            }
        } else if (o_.done == "events-wait" || o_.done == "events-poll") {
            events_.clear();
            const std::chrono::milliseconds wait(o_.done == "events-wait" && outstanding() != 0 ? 20 : 0);
            ctx_.poll_events(events_, o_.window, wait);
            raw::bump(calls.poll_events, 1);
            for (const auto& e : events_) {
                completed_++;
                not_delivered_ += e.type != mdp::event_type::delivered ? 1 : 0;
            }
        } else if (o_.done == "state") {
            while (completed_ < sent()) {
                const mdp::message_status s = ctx_.message_state(peer_, completed_ + 1);
                raw::bump(calls.message_state, 1);
                if (!ended(s)) {
                    return;
                }
            }
        } else {
            ids_.clear();
            for (uint64_t id = completed_ + 1; id <= sent() && ids_.size() < batch_size; id++) {
                ids_.push_back(id);
            }
            if (ids_.empty()) {
                return;
            }
            const auto states = ctx_.message_states(peer_, ids_);
            raw::bump(calls.message_states, 1);
            for (const auto s : states) {
                if (!ended(s)) {
                    return;
                }
            }
        }
    }

private:
    // claim_message() and commit_message() of `n` messages, one each, the id written into the first block; false when the
    // library had no room or refused.
    bool commit_blocks(size_t n)
    {
        for (size_t i = 0; i < n; i++) {
            mdp::claim_message_result c = slots_->claim_message(o_.size);
            raw::bump(calls.claim_message, 1);
            if (c.status != mdp::send_status::ok) {
                refused_++;
                return i != 0;
            }
            const uint64_t id = next_;
            std::memcpy(c.claim.blocks()[0].data, &id, sizeof(id));
            const mdp::commit_result done = slots_->commit_message(c.claim);
            raw::bump(calls.commit_message, 1);
            if (done.status != mdp::send_status::ok) {
                refused_++;
                return i != 0;
            }
            if (done.first != next_) {
                throw std::runtime_error("ids to one peer are not 1, 2, 3 ... in the order of the calls");
            }
            next_++;
        }
        return true;
    }

    // claim() and commit() of `n` messages; false when the library had no room or refused.
    bool commit(size_t n)
    {
        const mdp::claim_result claim = slots_->claim(n);
        raw::bump(calls.claim, 1);
        if (claim.slots.empty()) {
            refused_++;
            return false;
        }
        for (size_t i = 0; i < claim.slots.size(); i++) {
            const uint64_t id = next_ + i;
            std::memcpy(claim.slots[i].data, &id, sizeof(id));
            claim.slots[i].size = static_cast<uint32_t>(o_.size);
        }
        const mdp::commit_result done = slots_->commit(claim.slots.size());
        raw::bump(calls.commit, 1);
        if (done.status != mdp::send_status::ok) {
            refused_++;
            return false;
        }
        if (done.first != next_) {
            throw std::runtime_error("ids to one peer are not 1, 2, 3 ... in the order of the calls");
        }
        next_ += done.count;
        return true;
    }

    std::span<std::byte> message(size_t i) { return { payloads_.data() + i * o_.size, o_.size }; }
    void stamp(size_t i, uint64_t id) { std::memcpy(message(i).data(), &id, sizeof(id)); }

    bool accepted(const mdp::sent_message& r)
    {
        if (r.status != mdp::send_status::ok) {
            refused_++;
            return false;
        }
        if (r.id != next_) {
            throw std::runtime_error("ids to one peer are not 1, 2, 3 ... in the order of the calls");
        }
        next_++;
        return true;
    }

    bool ended(mdp::message_status s)
    {
        if (s == mdp::message_status::queued || s == mdp::message_status::sent) {
            return false;
        }
        completed_++;
        not_delivered_ += s != mdp::message_status::delivered ? 1 : 0;
        return true;
    }

    const options& o_;
    mdp::context& ctx_;
    mdp::peer_id peer_;
    std::vector<std::byte> payloads_;
    std::vector<mdp::outgoing_message> outgoing_;
    std::vector<mdp::event> events_;
    std::vector<mdp::msg_id> ids_;
    std::optional<mdp::batch_sender> slots_;
    std::array<mdp::completion, 64> ranges_{};
    uint64_t next_ = 1, completed_ = 0, not_delivered_ = 0, refused_ = 0;
};

void write_side(raw::json& j, const char* side, const window_reading& d, uint64_t messages)
{
    const double per_message = 1.0 / static_cast<double>(std::max<uint64_t>(1, messages));
    j.begin(side);
    j.begin("cpu_ns_per_message");
    for (const auto& [k, v] : d.cpu) {
        j.kv(k, static_cast<double>(v) * per_message);
    }
    j.end();
    j.begin("calls_per_message");
    for (const auto& [k, v] : d.calls) {
        if (v != 0) {
            j.kv(k, static_cast<double>(v) * per_message);
        }
    }
    j.end().end();
}

// The member functions a traffic run calls on its data path, "|" between them: those of mdp::context by their names, those
// of the classes of mdp/batch.h with the class before them.
std::string functions_of(const options& o)
{
    std::string f = o.send == "batch"           ? "send_batch(messages)"
                    : o.send == "list"          ? "send(peers, payload)"
                    : o.send == "claim"         ? "open_sender(peer)|batch_sender::claim(want)|batch_sender::commit(n)"
                    : o.send == "claim-message" ? "open_sender(peer)|batch_sender::claim_message(bytes)|batch_sender::commit_"
                                                  "message(c, bytes)|message_claim::blocks()"
                                                : "send(peer, payload)";
    f += o.done == "state"       ? "|message_state(peer, id)"
         : o.done == "states"    ? "|message_states(peer, ids)"
         : o.done == "completed" ? "|batch_sender::completed(out, timeout)"
                                 : "|poll_events(out, max, timeout)";
    f += o.recv == "take" || o.recv == "take-linearize"
             ? std::string("|open_receiver()|batch_receiver::take(max, timeout)|batch_receiver::release(n)") +
                   (o.recv == "take-linearize" ? "|linearize(v, out)" : "")
             : "|receive(out, max, timeout)";
    if (o.snapshot_ms != 0) {
        f += "|stats_snapshot()";
    }
    return f;
}

int traffic(const options& o)
{
    std::array<int, 2> down{}, up{};
    if (pipe(down.data()) != 0 || pipe(up.data()) != 0) {
        throw std::runtime_error("pipe");
    }
    const pid_t child = fork();
    if (child < 0) {
        throw std::runtime_error("fork");
    }
    if (child == 0) {
        close(down[1]);
        close(up[0]);
        prctl(PR_SET_NAME, "app");
        try {
            receiver(o, down[0], up[1]);
        } catch (const std::exception& e) {
            fprintf(stderr, "mdp_calls, receiving process: %s\n", e.what());
            _exit(2);
        }
        _exit(0);
    }
    close(down[0]);
    close(up[1]);
    prctl(PR_SET_NAME, "app");
    line_reader in(up[0]);
    mdp::context ctx(make_config(o, false));
    ctx.start();
    const mdp::peer_id peer = ctx.connect(mdp::resolve("127.0.0.1", in.need()));

    const int64_t duration = raw::parse_duration_ns(o.duration), warmup = raw::parse_duration_ns(o.warmup);
    const int64_t began = raw::now_ns();
    const int64_t t0 = o.count == 0 ? began + warmup : 0, t1 = o.count == 0 ? t0 + duration : 0;
    put(down[1], std::to_string(t0) + " " + std::to_string(t1));

    application app(o, ctx, peer);
    std::unique_ptr<sampler> samples;
    if (t0 != 0) {
        samples = std::make_unique<sampler>(t0, t1, [&] { return uint64_t{ 0 }; }, app.calls);
    }
    const uint64_t last = o.count != 0 ? o.count : ledger_ids - 1;
    uint64_t turns = 0, next_snapshot = 0;
    const auto done = [&] { return o.count != 0 ? app.sent() >= o.count : raw::now_ns() >= t1; };
    while (true) {
        app.fill(last);
        app.complete();
        if (o.snapshot_ms != 0 && now() >= next_snapshot) {
            (void)ctx.stats_snapshot();
            raw::bump(app.calls.stats_snapshot, 1);
            next_snapshot = now() + uint64_t{ o.snapshot_ms } * 1'000'000;
        }
        if ((o.count != 0 || ++turns % 64 == 0 || o.done == "events-wait") && done()) {
            break;
        }
        if (ctx.failed()) {
            throw std::runtime_error("the context failed");
        }
    }
    const window_reading own = samples ? samples->difference() : window_reading{};
    const uint64_t give_up = now() + 30'000'000'000;
    while (app.outstanding() != 0 && now() < give_up) {
        app.complete();
    }
    const double elapsed = static_cast<double>(raw::now_ns() - began) / 1e9;
    put(down[1], std::to_string(app.sent()));

    const window_reading theirs = parse_readings(in.need());
    std::array<uint64_t, 6> a{};
    const std::string ledger_line = in.need();
    size_t at = 0;
    for (uint64_t& v : a) {
        v = std::stoull(ledger_line.substr(at));
        at = ledger_line.find(' ', at) + 1;
    }
    const std::string dropped_line = in.need();
    std::array<uint64_t, 5> d{};
    for (size_t from = 0, k = 0; k < d.size(); k++) {
        d[k] = std::stoull(dropped_line.substr(from));
        from = dropped_line.find(' ', from) + 1;
    }
    const uint64_t queue_full = d[0], filtered = d[1];
    const mdp::stats mine_stats = ctx.stats_snapshot();
    const mdp::counters mine = mine_stats.counters;
    put(down[1], "done");
    int status = 0;
    waitpid(child, &status, 0);

    const bool all_once = a[0] == 1 && a[5] == 0 && app.not_delivered() == 0 && app.completed() == app.sent() &&
                          WIFEXITED(status) && WEXITSTATUS(status) == 0;
    const uint64_t messages = o.count == 0 ? theirs.messages : app.sent();
    const double seconds = o.count == 0 ? static_cast<double>(duration) / 1e9 : elapsed;

    raw::json j;
    j.begin().kv("program", "mdp_calls");
    j.begin("config")
        .kv("send", o.send)
        .kv("done", o.done)
        .kv("recv", o.recv)
        .kv("config", o.config)
        .kv("filter", o.filter)
        .kv("drop", o.drop)
        .kv("consume_ns", o.consume_ns)
        .kv("snapshot_ms", o.snapshot_ms)
        .kv("window", o.window)
        .kv("count", o.count)
        .kv("duration", o.duration)
        .kv("warmup", o.warmup)
        .kv("message_bytes", o.size)
        .kv("block", o.block)
        .end();
    j.kv("functions", functions_of(o));
    j.begin("rates").kv("messages_per_s", static_cast<double>(messages) / seconds).end();
    j.begin("accounting")
        .kv("all_once", all_once)
        .kv("sent", app.sent())
        .kv("delivered", a[1])
        .kv("missing", a[2])
        .kv("repeated", a[3])
        .kv("foreign", a[4])
        .kv("damaged", a[5])
        .kv("completed", app.completed())
        .kv("ended_not_delivered", app.not_delivered())
        .kv("refused_by_send", app.refused())
        .end();
    // What the library copied, over the whole run, per message sent: the sender's copy in, the receiver's placement, copy out
    // and linearize (stats.copies).
    const double per_sent = 1.0 / static_cast<double>(std::max<uint64_t>(1, app.sent()));
    j.begin("copies_bytes_per_message")
        .kv("in", static_cast<double>(mine_stats.copies.in_bytes) * per_sent)
        .kv("placed", static_cast<double>(d[2]) * per_sent)
        .kv("out", static_cast<double>(d[3]) * per_sent)
        .kv("linearized", static_cast<double>(d[4]) * per_sent)
        .end();
    j.begin("repair")
        .kv("injected", filtered)
        .kv("resent", mine.retransmissions_data)
        .kv("resent_early", resent_early(mine))
        .kv("queue_full", queue_full)
        .end();
    if (o.count == 0) {
        write_side(j, "sender", own, messages);
        write_side(j, "receiver", theirs, messages);
    }
    j.end();
    raw::write_document(o.json, j.text());
    return all_once ? 0 : 1;
}

// ---- the calls beside the data path ------------------------------------------------------------------------------------

struct timed
{
    std::string function, note;
    double ns = 0;
    uint64_t calls = 0;
};

// Nanoseconds a call of `f`, called `n` times in a loop.
double per_call(uint64_t n, const std::function<void()>& f)
{
    const uint64_t start = now();
    for (uint64_t i = 0; i < n; i++) {
        f();
    }
    return static_cast<double>(now() - start) / static_cast<double>(n);
}

int idle(const options& o)
{
    std::vector<timed> rows;
    const auto time = [&](const char* function, const char* note, uint64_t n, const std::function<void()>& f) {
        rows.push_back({ .function = function, .note = note, .ns = per_call(n, f), .calls = n });
    };

    // the life of a context: each part timed apart over the same instances
    const uint64_t lives = o.count != 0 ? 3 : 100;
    const mdp::config cfg = make_config(o, false);
    std::array<uint64_t, 4> spent{};
    for (uint64_t i = 0; i < lives; i++) {
        const uint64_t a = now();
        auto c = std::make_unique<mdp::context>(cfg);
        const uint64_t b = now();
        c->start();
        const uint64_t d = now();
        c->stop();
        const uint64_t e = now();
        c.reset();
        const uint64_t f = now();
        spent[0] += b - a;
        spent[1] += d - b;
        spent[2] += e - d;
        spent[3] += f - e;
    }
    const auto life = [&](const char* function, const char* note, uint64_t total) {
        rows.push_back({ .function = function,
                         .note = note,
                         .ns = static_cast<double>(total) / static_cast<double>(lives),
                         .calls = lives });
    };
    life("context(cfg)", "socket, buffers", spent[0]);
    life("start()", "the engine thread", spent[1]);
    life("stop(drain_timeout)", "timeout 0, no peer: join the thread", spent[2]);
    life("~context()", "after stop()", spent[3]);

    mdp::context other(make_config(o, true));
    other.start();
    const mdp::endpoint there = other.local_endpoint();
    mdp::context ctx(cfg);
    ctx.start();
    mdp::peer_id peer = ctx.connect(there);

    // 4096 messages sent and confirmed, so that there are states to ask about
    const std::vector<std::byte> payload(message_bytes, std::byte{ 1 });
    std::vector<mdp::received_message> got;
    std::vector<mdp::event> events;
    constexpr uint64_t tracked = 4096;
    for (uint64_t i = 0; i < tracked; i++) {
        if (ctx.send(peer, payload).status != mdp::send_status::ok) {
            throw std::runtime_error("send");
        }
    }
    uint64_t ended = 0, arrived = 0;
    const uint64_t give_up = now() + 30'000'000'000;
    while ((ended < tracked || arrived < tracked) && now() < give_up) {
        events.clear();
        got.clear();
        ended += ctx.poll_events(events, tracked, std::chrono::milliseconds(1));
        arrived += other.receive(got, tracked, std::chrono::milliseconds(1));
    }
    if (ended != tracked || arrived != tracked) {
        throw std::runtime_error("the messages of the setup did not end");
    }

    const uint64_t n = o.count != 0 ? o.count : 1'000'000;
    time("local_endpoint()", "", n, [&] { (void)ctx.local_endpoint(); });
    time("incarnation()", "", n, [&] { (void)ctx.incarnation(); });
    time("failed()", "", n, [&] { (void)ctx.failed(); });
    time("last_error()", "no error", n, [&] { (void)ctx.last_error(); });
    time("peer_count()", "1 peer", n, [&] { (void)ctx.peer_count(); });
    time("peer(id)", "", n, [&] { (void)ctx.peer(peer); });
    time("peers(which)", "all, 1 peer", n, [&] { (void)ctx.peers(); });
    time("stats_snapshot()", "1 peer", n / 100 + 1, [&] { (void)ctx.stats_snapshot(); });
    std::vector<mdp::message_record> records;
    time("message_trace(out)", "no trace kept", n, [&] { (void)ctx.message_trace(records); });
    time("receive(out, max, timeout)", "timeout 0, nothing there", n, [&] {
        got.clear();
        ctx.receive(got, 256);
    });
    time("poll_events(out, max, timeout)", "timeout 0, nothing there", n, [&] {
        events.clear();
        ctx.poll_events(events, 256);
    });
    time("message_state(peer, id)", "a delivered id", n, [&] { (void)ctx.message_state(peer, tracked / 2); });
    std::vector<mdp::msg_id> ids;
    for (uint64_t id = 1; id <= batch_size; id++) {
        ids.push_back(id);
    }
    time("message_states(peer, ids)", "62 delivered ids", n / 10 + 1, [&] { (void)ctx.message_states(peer, ids); });
    time("message_states(peer)", "4096 tracked messages", n / 10000 + 1, [&] { (void)ctx.message_states(peer); });
    time("connect(address)", "already connected", n / 10 + 1, [&] { (void)ctx.connect(there); });
    time("disconnect(peer)", "with the connect(address) that takes it back", n / 10 + 1, [&] {
        ctx.disconnect(peer);
        peer = ctx.connect(there);
    });
    time("blacklist(address, blocked)", "a block and its removal, one call of each", n / 100 + 1, [&] {
        ctx.blacklist(there, true);
        ctx.blacklist(there, false);
    });
    rows.back().ns /= 2;
    time("reset_peer(address)", "a new run toward the peer", o.count != 0 ? 3 : 1000, [&] { (void)ctx.reset_peer(there); });

    // the batch calls beside their data path
    {
        std::optional<mdp::batch_sender> out;
        std::optional<mdp::batch_receiver> in;
        std::array<mdp::completion, 64> ranges{};
        const uint64_t k = n / 100 + 1;
        std::array<uint64_t, 4> life_of{};
        for (uint64_t i = 0; i < k; i++) {
            const uint64_t a = now();
            out = ctx.open_sender(peer);
            const uint64_t b = now();
            out.reset();
            const uint64_t c = now();
            in = ctx.open_receiver();
            const uint64_t d = now();
            in.reset();
            life_of[0] += b - a;
            life_of[1] += c - b;
            life_of[2] += d - c;
            life_of[3] += now() - d;
        }
        const std::array<std::pair<const char*, const char*>, 4> names{ { { "open_sender(peer)", "" },
                                                                          { "batch_sender::~batch_sender()", "no slot held" },
                                                                          { "open_receiver()", "" },
                                                                          { "batch_receiver::~batch_receiver()",
                                                                            "no view held" } } };
        for (size_t i = 0; i < names.size(); i++) {
            rows.push_back({ .function = names[i].first,
                             .note = names[i].second,
                             .ns = static_cast<double>(life_of[i]) / static_cast<double>(k),
                             .calls = k });
        }
        out = ctx.open_sender(peer);
        in = ctx.open_receiver();
        if (!out || !in) {
            throw std::runtime_error("open_sender, open_receiver");
        }
        time("batch_sender::capacity()", "", n, [&] { (void)out->capacity(); });
        time("batch_sender::peer()", "", n, [&] { (void)out->peer(); });
        time("batch_sender::claim(want)", "62 slots held already", n / 10 + 1, [&] { (void)out->claim(batch_size); });
        time("batch_sender::commit(n)", "0 slots", n, [&] { (void)out->commit(0); });
        time("batch_sender::completed(out, timeout)", "timeout 0, nothing awaited", n, [&] { (void)out->completed(ranges); });
        time("batch_receiver::take(max, timeout)", "timeout 0, nothing there", n, [&] { (void)in->take(256); });
        time("batch_receiver::release(n)", "nothing held", n, [&] { (void)in->release(256); });
        time("batch_receiver::held()", "", n, [&] { (void)in->held(); });

        // messages of several blocks (block_size 1 KiB): a claim of 8 and of 256 blocks, given back unused, and the calls on it
        const uint64_t kk = n / 100 + 1;
        for (const uint64_t blocks : { uint64_t{ 8 }, uint64_t{ 256 } }) {
            const std::string at = std::to_string(blocks) + " blocks, ";
            const uint64_t bytes = blocks * 1024;
            std::vector<mdp::claim_message_result> held(1);
            uint64_t made = 0, given = 0;
            for (uint64_t i = 0; i < kk; i++) {
                const uint64_t t0 = now();
                held[0] = out->claim_message(bytes);
                const uint64_t t1 = now();
                held[0].claim = mdp::message_claim();
                made += t1 - t0;
                given += now() - t1;
            }
            rows.push_back({ .function = "batch_sender::claim_message(bytes)",
                             .note = at + "claimed and given back",
                             .ns = static_cast<double>(made) / static_cast<double>(kk),
                             .calls = kk });
            rows.push_back({ .function = "message_claim::~message_claim()",
                             .note = at + "not committed",
                             .ns = static_cast<double>(given) / static_cast<double>(kk),
                             .calls = kk });
            // commit_message(): the claim made outside the timing, 16 messages a round, the outcomes and the arrivals drained
            const uint64_t rounds = std::max<uint64_t>(1, kk / 16);
            uint64_t committed = 0, spent_on_commit = 0;
            for (uint64_t r = 0; r < rounds; r++) {
                std::array<mdp::claim_message_result, 16> claims;
                size_t have = 0;
                for (auto& c : claims) {
                    c = out->claim_message(bytes);
                    if (c.status != mdp::send_status::ok) {
                        break;
                    }
                    have++;
                }
                const uint64_t t0 = now();
                for (size_t i = 0; i < have; i++) {
                    (void)out->commit_message(claims[i].claim);
                }
                spent_on_commit += now() - t0;
                committed += have;
                uint64_t ended_now = 0, in_now = 0;
                const uint64_t until = now() + 10'000'000'000;
                std::vector<mdp::received_message> sink;
                while ((ended_now < have || in_now < have) && now() < until) {
                    const size_t reported = out->completed(ranges, std::chrono::milliseconds(0));
                    for (size_t i = 0; i < reported; i++) {
                        ended_now += ranges[i].count;
                    }
                    sink.clear();
                    in_now += other.receive(sink, 64, std::chrono::milliseconds(1));
                }
                if (ended_now < have || in_now < have) {
                    throw std::runtime_error("the messages of commit_message did not end");
                }
            }
            rows.push_back({ .function = "batch_sender::commit_message(c, bytes)",
                             .note = at + "one message, its claim made before",
                             .ns = static_cast<double>(spent_on_commit) / static_cast<double>(std::max<uint64_t>(1, committed)),
                             .calls = committed });
            // linearize(): one received message of this size, copied out again and again
            auto rx = other.open_receiver();
            const std::vector<std::byte> big(bytes, std::byte{ 2 });
            if (ctx.send(peer, big).status != mdp::send_status::ok) {
                throw std::runtime_error("send");
            }
            std::span<const mdp::received_view> views;
            const uint64_t waits_until = now() + 10'000'000'000;
            while (views.empty() && now() < waits_until) {
                events.clear();
                ctx.poll_events(events, 64);
                views = rx->take(1, std::chrono::milliseconds(1));
            }
            if (views.empty()) {
                throw std::runtime_error("no view for linearize");
            }
            std::vector<std::byte> own(bytes);
            time("linearize(v, out)", (at + "into the application's buffer").c_str(), kk, [&] {
                (void)mdp::linearize(views[0], own);
            });
            rx->release(views.size());
        }
        {
            auto c = out->claim_message(1024);
            time("message_claim::blocks()", "", n, [&] { (void)c.claim.blocks(); });
            time("message_claim::size()", "", n, [&] { (void)c.claim.size(); });
            time("message_claim::operator bool()", "", n, [&] { (void)static_cast<bool>(c.claim); });
        }
    }

    // stop with the drain sequence, with one connected peer and nothing pending
    const auto stops = [&](const char* function, const char* note, const std::function<void(mdp::context&)>& stop) {
        const uint64_t k = o.count != 0 ? 2 : 20;
        uint64_t total = 0;
        for (uint64_t i = 0; i < k; i++) {
            mdp::context c(cfg);
            c.start();
            const mdp::peer_id p = c.connect(there);
            if (c.send(p, payload).status != mdp::send_status::ok) {
                throw std::runtime_error("send");
            }
            events.clear();
            c.poll_events(events, 1, std::chrono::milliseconds(2000));
            got.clear();
            other.receive(got, 16, std::chrono::milliseconds(2000));
            const uint64_t a = now();
            stop(c);
            total += now() - a;
        }
        rows.push_back(
            { .function = function, .note = note, .ns = static_cast<double>(total) / static_cast<double>(k), .calls = k });
    };
    stops("stop(drain_timeout)", "1 s, one peer, nothing pending: the closing sequence", [](mdp::context& c) {
        c.stop(std::chrono::milliseconds(1000));
    });
    stops("stop(network_timeout, application_timeout)", "1 s each, one peer, nothing pending", [](mdp::context& c) {
        c.stop(std::chrono::milliseconds(1000), std::chrono::milliseconds(1000));
    });

    raw::json j;
    j.begin().kv("program", "mdp_calls").kv("mode", "idle");
    j.begin("config").kv("config", o.config).kv("count", o.count).end();
    j.begin("calls");
    for (size_t i = 0; i < rows.size(); i++) {
        j.begin(std::to_string(i))
            .kv("function", rows[i].function)
            .kv("note", rows[i].note)
            .kv("ns", rows[i].ns)
            .kv("calls", rows[i].calls)
            .end();
    }
    j.end().end();
    raw::write_document(o.json, j.text());
    return 0;
}

} // namespace

namespace {

int parse_and_run(int argc, char** argv)
{
    CLI::App app{ "mdp_calls: what the calls of the library cost, 1 KiB one way (docs/raw-programs.md)" };
    options o;
    app.add_option(
           "--send",
           o.send,
           "one: send(peer, payload); batch: send_batch() of 62; list: send(peers, payload); claim: claim() and commit() "
           "of 62 slots; claim-message: claim_message() and commit_message(), a message each")
        ->check(CLI::IsMember({ "one", "batch", "list", "claim", "claim-message" }))
        ->capture_default_str();
    app.add_option(
           "--done", o.done, "how the sender learns that a message ended (completed: with --send claim, and then always)")
        ->check(CLI::IsMember({ "events-wait", "events-poll", "state", "states", "completed" }))
        ->capture_default_str();
    app.add_option("--recv",
                   o.recv,
                   "wait or poll for up to 256 messages, one message a call, take() views of up to 256, or take() and "
                   "linearize() into the application's memory")
        ->check(CLI::IsMember({ "wait", "poll", "one", "take", "take-linearize" }))
        ->capture_default_str();
    app.add_option("--size", o.size, "bytes of a message")->check(CLI::PositiveNumber)->capture_default_str();
    app.add_option("--block", o.block, "block_size of both contexts (0: the library's)");
    app.add_option("--config", o.config, "configuration keys of both contexts, key=value;...");
    app.add_flag("--filter", o.filter, "both contexts have a packet filter that lets everything through");
    app.add_option("--drop", o.drop, "the receiver's filter drops every Nth data datagram");
    app.add_option("--consume-ns", o.consume_ns, "the receiving application spends this long on every message");
    app.add_option("--snapshot-ms", o.snapshot_ms, "both applications also call stats_snapshot() this often");
    app.add_option("--window", o.window, "messages not yet completed")->check(CLI::PositiveNumber)->capture_default_str();
    app.add_option("--count", o.count, "messages to send, then end (0: a window of --duration); with --idle: calls of each");
    app.add_option("--duration", o.duration, "the window")->capture_default_str();
    app.add_option("--warmup", o.warmup, "before the window")->capture_default_str();
    app.add_flag("--idle", o.idle, "time the calls that are not the data path");
    app.add_option("--json", o.json, "write the document here (the standard output without it)");
    CLI11_PARSE(app, argc, argv);
    const bool claims = o.send == "claim" || o.send == "claim-message";
    if (claims && app.count("--done") == 0) {
        o.done = "completed"; // committed messages make no events
    }
    if (claims != (o.done == "completed")) {
        throw std::runtime_error("--done completed goes with --send claim and claim-message, and they with no other --done");
    }
    if (o.send == "claim" && o.size > (o.block != 0 ? o.block : message_bytes)) {
        throw std::runtime_error("--send claim: a slot is one datagram; use claim-message for --size above the block size");
    }
    if (o.size < sizeof(uint64_t)) {
        throw std::runtime_error("--size is at least 8: the id of a message is written into it");
    }
    if (o.count >= ledger_ids) {
        throw std::runtime_error("--count is too large");
    }
    return o.idle ? idle(o) : traffic(o);
}

} // namespace

int main(int argc, char** argv)
{
    try {
        return parse_and_run(argc, argv);
    } catch (const std::exception& e) {
        fprintf(stderr, "mdp_calls: %s\n", e.what());
        return 2;
    }
}
