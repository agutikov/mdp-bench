// raw_mdp: one pair of peers over the loopback with the library's wire format and guarantees and nothing else of the
// library around them, to say what the protocol itself costs and what each piece of a library adds to it
// (docs/raw-programs.md). One peer a side, one message size of one block (1 KiB), no connect, hello, stop or restart; but
// the library's header and confirmation codec (wire), its sender window (retention, retransmission deadlines, watermark)
// and its receiver window (duplicate detection, confirmation entries and their repeats), linked from libmdp. Every message
// carries its id and the consumer records it in a ledger: a run is good only when every id sent arrived exactly once.
//
// Forms:
//   inline    one thread a side: it is the application and the protocol
//   threads   two a side: the application's thread and a protocol thread that owns all protocol state and the socket,
//             joined by single-producer single-consumer rings; --split-tx and --split-rx add a thread that only calls
//             sendmmsg, or only recvmmsg
//
// Every thread spins; its time is split by the time stamp counter into what it did and the polls that found nothing, and
// reported in nanoseconds a delivered message.

#include "kernel.h"

#include "delivery_ledger.h"
#include "raw_common.h"

#include "mdp/buffer.h"
#include "receiver_window.h"
#include "sender_window.h"
#include "wire.h"

#include <CLI/CLI.hpp>

#include <poll.h>
#include <x86intrin.h>

#include <algorithm>
#include <array>
#include <atomic>
#include <bit>
#include <chrono>
#include <condition_variable>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <deque>
#include <memory>
#include <mutex>
#include <span>
#include <string>
#include <thread>
#include <vector>

namespace raw_mdp {
namespace {

namespace wire = mdp::wire;
using mdp::receiver_window;
using mdp::time_point;
using window_t = mdp::basic_sender_window<mdp::pending_ring>;
using clk = std::chrono::steady_clock;
using raw::bump;

constexpr size_t payload_size = 1024;
constexpr size_t header_size = wire::header_size;
constexpr size_t dgram = header_size + payload_size;
constexpr uint64_t inc_tx = 0x1000, inc_rx = 0x2000;
constexpr uint64_t ledger_ids = uint64_t{ 1 } << 29U; // the most ids a run can send

struct options
{
    std::string form = "inline";
    bool split_tx = false, split_rx = false;
    std::string protocol = "on"; // off: header codec only, nothing confirmed or kept
    bool tx_copy = false;        // the application's buffer is copied into the datagram slot (a send() that takes a span)
    bool rx_view = false;        // inline: the message is read in the receive slot, not copied out of it
    bool rx_copy = false;        // threads: the application's thread copies each message into a buffer of its own
    std::string fill = "stamp";  // stamp: 8 bytes written and read; full: all 1 KiB written and read
    std::string clock = "batch"; // batch | datagram
    std::string stats = "batch"; // batch | datagram (relaxed atomic adds, instance and peer, as the library counts)
    bool heap = false;           // an allocation a message on both sides
    bool lock = false;           // an uncontended mutex a message on both sides
    bool events = false;         // an event a delivered message through a mutex queue with a notification
    bool events_batch = false;   // the events of one read of confirmations queued under one lock, one notification
    bool checksum = false;
    unsigned segments = 62;   // datagrams to one UDP_SEGMENT message
    unsigned calls = 8;       // messages one sendmmsg() carries at most
    uint64_t flight = 2048;   // datagrams sent and not confirmed, at most
    uint64_t span = 8192;     // ids ahead of the watermark, at most (a power of two): the slots of the send pool
    uint64_t announce = 1024; // the sender's watermark is sent when it has advanced by this much
    uint64_t conf_min = 0;    // entries that wait before they are sent while data keeps coming (0: after every receive)
    uint64_t drop = 0;        // the receiver drops every Nth data datagram
    uint64_t early = 0;       // send an id again at once when ids this far above it are confirmed (0: timers only)
    unsigned rto_ms = 200;
    uint64_t ring = 16384;     // threads: messages the delivery ring holds (a power of two)
    uint64_t consume_ns = 0;   // the consumer takes this long a message
    std::string slow = "hold"; // threads, a slow consumer: hold (no confirmations while the ring is over half full) |
                               // drop (a message that finds the ring full is not confirmed)
    std::string idle = "spin"; // a protocol thread with nothing to do: spin, or sleep in ppoll on its socket (100 us)
    uint64_t count = 0;        // messages to send, then end; 0: a window of --duration after --warmup
    std::string duration = "3s", warmup = "1s";
    std::string cpus; // tx-protocol, rx-protocol, tx-app, rx-app, tx-send, rx-drain
    std::string json;
};

inline void relax()
{
    _mm_pause();
}

inline uint64_t cycles()
{
    return static_cast<uint64_t>(__rdtsc());
}

// What a protocol thread does when it found nothing to do.
inline void rest(bool sleep, int fd)
{
    if (!sleep) {
        relax();
        return;
    }
    pollfd p{ fd, POLLIN, 0 };
    const timespec t{ 0, 100'000 };
    ppoll(&p, 1, &t, nullptr);
}

// ---- time of a thread by what it did -----------------------------------------------------------------------------------

enum bucket : unsigned
{
    b_idle,
    b_app,     // the application's own work
    b_intake,  // ids given, records made
    b_build,   // headers written, datagrams laid out
    b_send,    // inside sendmmsg
    b_recv,    // inside recvmmsg
    b_handle,  // datagrams parsed, windows asked, messages handed on
    b_confirm, // confirmations built or read, records ended
    b_timer,   // retransmissions
    b_count
};
constexpr std::array<const char*, b_count> bucket_names = { "idle", "app",    "intake",  "build", "send",
                                                            "recv", "handle", "confirm", "timer" };

struct alignas(64) thread_time
{
    std::string name;
    std::array<std::atomic<uint64_t>, b_count> spent{};
    uint64_t mark = 0;
    void start() { mark = cycles(); }
    // The time since the last mark goes to `b`, or to idle when nothing was done in it.
    void lap(bucket b, bool did = true)
    {
        const uint64_t t = cycles();
        bump(spent[did ? b : b_idle], t - mark);
        mark = t;
    }
};

// ---- the features of a library that are switched on to price them ------------------------------------------------------

struct counters
{
    std::array<std::atomic<uint64_t>, 24> c{};
    // what the library adds for one datagram: class packets and bytes, totals
    void datagram(uint64_t bytes)
    {
        c[0].fetch_add(1, std::memory_order_relaxed);
        c[1].fetch_add(bytes, std::memory_order_relaxed);
        c[2].fetch_add(1, std::memory_order_relaxed);
        c[3].fetch_add(bytes, std::memory_order_relaxed);
    }
};

class event_queue
{
public:
    void push(uint64_t id)
    {
        {
            const std::scoped_lock l(m_);
            add(id);
            some_.store(true, std::memory_order_relaxed);
        }
        cv_.notify_all();
    }

    template<class E>
    void push_all(const E& events)
    {
        {
            const std::scoped_lock l(m_);
            for (const auto& e : events) {
                add(e.id);
            }
            some_.store(true, std::memory_order_relaxed);
        }
        cv_.notify_all();
    }

    void drain()
    {
        if (!some_.load(std::memory_order_relaxed)) {
            return;
        }
        const std::scoped_lock l(m_);
        some_.store(false, std::memory_order_relaxed);
        q_.clear();
    }

private:
    void add(uint64_t id)
    {
        if (q_.size() >= 100'000) {
            q_.pop_front();
        }
        q_.emplace_back(0, id);
    }

    std::mutex m_;
    std::condition_variable cv_;
    std::deque<std::pair<uint32_t, uint64_t>> q_;
    std::atomic<bool> some_{ false };
};

// ---- shared state of a run ---------------------------------------------------------------------------------------------

struct run_state
{
    explicit run_state(const options& opt) : o(opt) {}
    const options o;
    std::atomic<bool> stop_produce{ false }, stop_tx{ false }, stop_rx{ false };
    // consumer side
    raw::delivery_ledger ledger{ ledger_ids };
    std::atomic<uint64_t> damaged{ 0 };
    // sender side, read for the report
    std::atomic<uint64_t> sent{ 0 }, resent_timer{ 0 }, resent_early{ 0 }, timed_out{ 0 };
    std::atomic<uint64_t> tx_calls{ 0 }, tx_datagrams{ 0 }, rx_calls{ 0 }, rx_datagrams{ 0 };
    std::atomic<uint64_t> rx_dups{ 0 }, rx_ring_full{ 0 }, injected{ 0 }, conf_datagrams{ 0 };
    std::atomic<bool> drained{ false };
};

void consume(run_state& rs, const std::byte* data)
{
    const options& o = rs.o;
    uint64_t id = 0;
    memcpy(&id, data, sizeof(id));
    if (o.fill == "full") {
        uint64_t sum = 0;
        for (size_t i = 8; i + 8 <= payload_size; i += 8) {
            uint64_t v = 0;
            memcpy(&v, data + i, 8);
            sum += v ^ id;
        }
        if (sum != 0) {
            bump(rs.damaged, 1);
        }
    }
    if (!rs.ledger.record(id)) {
        return;
    }
    if (o.consume_ns != 0) {
        const auto until = clk::now() + std::chrono::nanoseconds(o.consume_ns);
        while (clk::now() < until) {
        }
    }
}

// The application's write of message `id` into `data`.
void produce(const options& o, std::byte* data, uint64_t id)
{
    memcpy(data, &id, sizeof(id));
    if (o.fill == "full") {
        for (size_t i = 8; i + 8 <= payload_size; i += 8) {
            memcpy(data + i, &id, sizeof(id));
        }
    }
}

// ---- the sending side --------------------------------------------------------------------------------------------------

// A datagram that says the sender's watermark.
using announcement = std::array<std::byte, header_size + wire::confirmation_prefix_bytes>;
constexpr size_t jobs = 8; // sendmmsg calls that may wait for the transmitter (--split-tx)

struct tx_side
{
    tx_side(run_state& r, int sock, const sockaddr_in& to) :
        rs(r), o(r.o), fd(sock), peer(to), mask(o.span - 1), last_id(o.count != 0 ? o.count : ledger_ids - 1),
        pool(o.span * dgram), state(o.span), swin(window_params(o))
    {
        pinned.reserve(o.span);
        for (uint64_t i = 0; i < o.span; i++) {
            pinned.push_back(std::make_shared<const mdp::buffer>(payload_size));
        }
        for (size_t i = 0; i < jobs; i++) {
            // room for a whole flight sent again, one datagram a message at worst, beside new data and the watermark
            job.push_back(std::make_unique<tx_job>(o.calls + 2 * o.flight + 16, &peer));
        }
    }

    static window_t::params window_params(const options& opt)
    {
        window_t::params p;
        p.retransmission_timeout = std::chrono::milliseconds(opt.rto_ms);
        p.block_size = payload_size;
        p.id_span = opt.span;
        return p;
    }

    std::byte* slot(uint64_t id) { return pool.data() + (id & mask) * dgram; }

    // The highest id the application may write now.
    uint64_t writable() { return std::min(swin.watermark() + o.span - 1, last_id); }

    void app_write(uint64_t id)
    {
        std::byte* data = slot(id) + header_size;
        if (o.tx_copy) {
            produce(o, app_scratch.data(), id);
            memcpy(data, app_scratch.data(), payload_size);
        } else {
            produce(o, data, id);
        }
    }

    void header(uint64_t id)
    {
        std::byte* s = slot(id);
        wire::encode_header({ .id = id, .size = payload_size }, std::span<std::byte, header_size>(s, header_size));
        wire::seal(std::span<std::byte, header_size>(s, header_size), { s + header_size, payload_size }, o.checksum);
    }

    // Reads what the receiver said. Returns whether anything came.
    bool confirmations(time_point now)
    {
        if (in.receive(fd) <= 0) {
            return false;
        }
        words.clear();
        in.for_each_datagram([&](std::span<const std::byte> d) {
            const wire::parsed p = wire::parse(d, false, o.checksum, payload_size);
            if ((p.cls != wire::pkt_class::confirmation && p.cls != wire::pkt_class::heartbeat) || p.answers() != inc_tx) {
                return;
            }
            p.for_each_word_entry([&](const wire::entry_view& e) { words.push_back(e.word); });
        });
        if (words.empty()) {
            return true;
        }
        const auto a = swin.on_entries(words, now);
        for (const auto& e : a.events) {
            state[e.id & mask] = 2;
            max_confirmed = std::max(max_confirmed, e.id);
            if (o.events) {
                events.push(e.id);
            }
        }
        if (o.events_batch && !a.events.empty()) {
            events.push_all(a.events);
        }
        return true;
    }

    // What is due by the clock, and what later confirmations say is lost.
    bool retransmit(time_point now, tx_job& j)
    {
        bool did = false;
        if (o.early != 0) {
            did = retransmit_early(j);
        }
        if (swin.next_deadline() <= now) {
            const auto a = swin.poll(now);
            uint64_t first = 0, n = 0; // consecutive ids are one segmented message
            for (const auto& t : a.retransmit) {
                if (n != 0 && t.id == first + n && n < o.segments && (t.id & mask) != 0) {
                    n++;
                    continue;
                }
                if (n != 0) {
                    j.add(slot(first), n * dgram, dgram);
                }
                first = t.id;
                n = 1;
            }
            if (n != 0) {
                j.add(slot(first), n * dgram, dgram);
            }
            bump(rs.resent_timer, a.retransmit.size());
            bump(rs.timed_out, a.events.size());
            did = true;
        }
        return did;
    }

    // An unconfirmed id `early` below a confirmed one is sent again, and again when ids that far above what was newest then
    // are confirmed.
    bool retransmit_early(tx_job& j)
    {
        bool did = false;
        const uint64_t w = swin.watermark();
        scan = std::max(scan, w + 1);
        while (scan + o.early <= max_confirmed && !j.full()) {
            if (state[scan & mask] != 2) {
                j.add(slot(scan), dgram, dgram);
                resent.push_back({ scan, next_id - 1 });
                bump(rs.resent_early, 1);
                did = true;
            }
            scan++;
        }
        while (!resent.empty() && !j.full()) {
            const again a = resent.front();
            if (a.id <= w || state[a.id & mask] == 2) {
                resent.pop_front();
                continue;
            }
            if (a.newest + o.early > max_confirmed) {
                break;
            }
            resent.pop_front();
            j.add(slot(a.id), dgram, dgram);
            resent.push_back({ a.id, next_id - 1 });
            bump(rs.resent_early, 1);
            did = true;
        }
        return did;
    }

    // Takes ids up to `have` into the window; returns how many.
    uint64_t intake(uint64_t have, time_point now)
    {
        const uint64_t pending = swin.pending();
        const uint64_t room = pending < o.flight ? o.flight - pending : 0;
        const uint64_t most = std::min<uint64_t>(room, uint64_t{ o.segments } * o.calls);
        const uint64_t last = std::min({ have, writable(), next_id + most - 1 });
        if (last < next_id) {
            return 0;
        }
        const uint64_t first = next_id;
        for (uint64_t id = first; id <= last; id++) {
            if (o.clock == "datagram") {
                now = clk::now();
            }
            if (o.heap) {
                // what the library does today: a buffer made of the application's bytes, then a copy of it into the
                // datagram slot
                auto copy =
                    std::make_shared<const mdp::buffer>(std::span<const std::byte>(slot(id) + header_size, payload_size));
                memcpy(slot(id) + header_size, copy->data(), payload_size);
                swin.on_sent(id, std::move(copy), now);
            } else {
                swin.on_sent(id, pinned[id & mask], now);
            }
            state[id & mask] = 1;
        }
        next_id = last + 1;
        return last - first + 1;
    }

    // Headers and the messages of the new ids [first, next_id).
    void build(uint64_t first, tx_job& j)
    {
        for (uint64_t id = first; id < next_id; id++) {
            header(id);
            if (o.stats == "datagram") {
                inst.datagram(dgram);
                per_peer.datagram(dgram);
            }
        }
        uint64_t id = first;
        while (id < next_id) {
            const uint64_t to_wrap = o.span - (id & mask);
            const uint64_t n = std::min<uint64_t>({ next_id - id, o.segments, to_wrap });
            j.add(slot(id), n * dgram, dgram);
            id += n;
        }
    }

    // `hb` is the datagram's own storage: one a job, so that a job still being sent is not written over.
    void announce(tx_job& j, announcement& hb, bool idle)
    {
        const uint64_t w = swin.watermark();
        if (w < announced + o.announce && !(idle && w > announced)) {
            return;
        }
        announced = w;
        wire::encode_header({ .flags = static_cast<uint8_t>(wire::flag_service | wire::service_confirmation),
                              .id = inc_rx,
                              .size = wire::confirmation_prefix_bytes },
                            std::span<std::byte, header_size>(hb.data(), header_size));
        wire::encode_confirmation({ hb.data() + header_size, wire::confirmation_prefix_bytes }, w, inc_tx, {});
        wire::seal(std::span<std::byte, header_size>(hb.data(), header_size),
                   { hb.data() + header_size, wire::confirmation_prefix_bytes },
                   o.checksum);
        j.add(hb.data(), hb.size(), hb.size());
    }

    // The highest id the application has written: its own in the inline form (written here), the application thread's
    // otherwise.
    uint64_t take_written(thread_time& t)
    {
        if (o.form == "threads") {
            if (!rs.stop_produce.load(std::memory_order_relaxed)) {
                return produced.load(std::memory_order_acquire);
            }
        }
        if (rs.stop_produce.load(std::memory_order_relaxed)) {
            if (done_at == 0) {
                done_at = o.form == "threads" ? produced.load(std::memory_order_acquire) : next_id - 1;
                done_at = std::max<uint64_t>(done_at, 1);
            }
            return done_at;
        }
        // the application's part of the inline form: write what may be sent now
        const uint64_t batch = uint64_t{ o.segments } * o.calls;
        const uint64_t room = swin.pending() < o.flight ? o.flight - swin.pending() : 0;
        const uint64_t want = o.protocol == "on" ? std::min({ writable(), next_id - 1 + std::min(room, batch) })
                                                 : std::min(next_id - 1 + batch, last_id);
        for (uint64_t id = std::max(written + 1, next_id); id <= want; id++) {
            app_write(id);
            if (o.lock) {
                const std::scoped_lock l(lock);
            }
        }
        const bool wrote = want > written;
        written = std::max(written, want);
        t.lap(b_app, wrote);
        return written;
    }

    // The protocol thread of both forms; in the inline form it is also the application.
    void protocol(thread_time& t)
    {
        const bool threads = o.form == "threads";
        const bool reliable = o.protocol == "on";
        t.start();
        while (!rs.stop_tx.load(std::memory_order_relaxed)) {
            const time_point now = clk::now();
            tx_job* j = job[0].get();
            size_t at = 0;
            if (o.split_tx) {
                const uint64_t tail = job_tail.load(std::memory_order_relaxed);
                if (tail - job_head.load(std::memory_order_acquire) >= jobs) {
                    relax();
                    t.lap(b_idle);
                    continue;
                }
                at = tail % jobs;
                j = job[at].get();
            }
            bool did = false;
            if (reliable) {
                const bool got = confirmations(now);
                if (threads) {
                    released.store(swin.watermark(), std::memory_order_release);
                }
                t.lap(b_confirm, got);
                did = retransmit(now, *j);
                t.lap(b_timer, did);
            }
            const uint64_t have = take_written(t);
            const uint64_t first = next_id;
            if (reliable) {
                const uint64_t n = intake(have, now);
                t.lap(b_intake, n != 0);
                did = did || n != 0;
            } else {
                next_id = std::max(next_id, std::min(have, next_id + uint64_t{ o.segments } * o.calls - 1) + 1);
                did = next_id != first;
            }
            build(first, *j);
            if (reliable) {
                announce(*j, watermarks[at], !did);
            }
            rs.sent.store(next_id - 1, std::memory_order_relaxed);
            t.lap(b_build, next_id != first);
            const uint64_t end = rs.stop_produce.load(std::memory_order_relaxed) ? done_at : o.count;
            if (end != 0 && next_id > end && (!reliable || swin.empty())) {
                rs.drained.store(true);
            }
            if ((o.events || o.events_batch) && !threads) {
                events.drain();
            }
            if (!j->empty()) {
                bump(rs.tx_datagrams, j->datagrams(dgram));
                bump(rs.tx_calls, 1);
                if (o.split_tx) {
                    job_tail.store(job_tail.load(std::memory_order_relaxed) + 1, std::memory_order_release);
                } else {
                    j->send(fd);
                }
                t.lap(b_send);
            } else {
                rest(o.idle == "sleep", fd);
                t.lap(b_idle);
            }
        }
    }

    void transmitter(thread_time& t)
    {
        t.start();
        uint64_t head = 0;
        while (!rs.stop_tx.load(std::memory_order_relaxed)) {
            if (head == job_tail.load(std::memory_order_acquire)) {
                relax();
                t.lap(b_idle);
                continue;
            }
            job[head % jobs]->send(fd);
            job_head.store(++head, std::memory_order_release);
            t.lap(b_send);
        }
    }

    // The application's thread of the threads form.
    void application(thread_time& t)
    {
        uint64_t id = 1;
        t.start();
        while (!rs.stop_tx.load(std::memory_order_relaxed) && !rs.stop_produce.load(std::memory_order_relaxed)) {
            const uint64_t limit = std::min(released.load(std::memory_order_acquire) + o.span - 1, last_id);
            const uint64_t last = std::min(limit, id + o.segments - 1);
            const bool any = last >= id;
            while (id <= last) {
                app_write(id);
                if (o.lock) {
                    const std::scoped_lock l(lock);
                }
                id++;
            }
            if (any) {
                produced.store(id - 1, std::memory_order_release);
            } else {
                relax();
            }
            if (o.events || o.events_batch) {
                events.drain();
            }
            t.lap(b_app, any);
        }
    }

    struct again
    {
        uint64_t id, newest;
    };

    run_state& rs;
    const options& o;
    int fd;
    sockaddr_in peer;
    uint64_t mask;
    uint64_t last_id;            // the last id this run may send
    std::vector<std::byte> pool; // span slots of header + payload, in id order: a run of ids is one iovec
    std::vector<std::shared_ptr<const mdp::buffer>> pinned;
    std::vector<uint8_t> state; // by id: 1 sent, 2 confirmed (what message_state() reads, and the early retransmission)
    window_t swin;
    std::array<announcement, jobs> watermarks{}; // the watermark datagram of each job
    std::vector<std::byte> app_scratch = std::vector<std::byte>(payload_size);
    rx_batch in;
    std::vector<uint64_t> words;
    uint64_t next_id = 1, announced = 0, max_confirmed = 0, scan = 1, written = 0, done_at = 0;
    std::deque<again> resent; // sent again early, with the newest id sent when it was
    counters inst, per_peer;
    event_queue events;
    std::mutex lock;

    // threads form
    alignas(64) std::atomic<uint64_t> produced{ 0 }; // ids the application has written
    alignas(64) std::atomic<uint64_t> released{ 0 }; // ids settled: their slots are the application's again

    // split: jobs for the transmitter
    std::vector<std::unique_ptr<tx_job>> job;
    alignas(64) std::atomic<uint64_t> job_tail{ 0 };
    alignas(64) std::atomic<uint64_t> job_head{ 0 };
};

// ---- the receiving side ------------------------------------------------------------------------------------------------

struct rx_side
{
    rx_side(run_state& r, int sock, const sockaddr_in& to) :
        rs(r), o(r.o), fd(sock), peer(to), rwin(window_params(o)), out(conf_max, &peer), mask(o.ring - 1),
        blocks(o.ring * payload_size), heap_ring(o.heap ? o.ring : 0)
    {
        const size_t n = o.split_rx ? batches : 1;
        for (size_t i = 0; i < n; i++) {
            batch.push_back(std::make_unique<rx_batch>());
        }
    }

    static receiver_window::params window_params(const options& opt)
    {
        receiver_window::params p;
        p.id_span = opt.span;
        p.block_size = payload_size;
        p.max_message_size = 8 * (payload_size - 24) * payload_size;
        return p;
    }

    bool deliver(const std::byte* data)
    {
        if (o.form != "threads") {
            if (o.heap) {
                const mdp::buffer b(std::span<const std::byte>(data, payload_size));
                consume(rs, b.data());
            } else if (o.rx_view) {
                consume(rs, data);
            } else {
                std::byte* block = blocks.data() + (tail++ & mask) * payload_size;
                memcpy(block, data, payload_size);
                consume(rs, block);
            }
            return true;
        }
        if (tail - head_cache >= o.ring) {
            head_cache = consumed.load(std::memory_order_acquire);
            if (tail - head_cache >= o.ring) {
                return false;
            }
        }
        if (o.heap) {
            heap_ring[tail & mask] = mdp::buffer(std::span<const std::byte>(data, payload_size));
        } else {
            memcpy(blocks.data() + (tail & mask) * payload_size, data, payload_size);
        }
        tail++;
        return true;
    }

    void datagram(std::span<const std::byte> d, time_point& now)
    {
        if (o.drop != 0 && d.size() == dgram && ++seen_data % o.drop == 0) {
            bump(rs.injected, 1);
            return;
        }
        const wire::parsed p = wire::parse(d, false, o.checksum, payload_size);
        if (o.clock == "datagram") {
            now = clk::now();
        }
        if (o.stats == "datagram") {
            inst.datagram(d.size());
            per_peer.datagram(d.size());
        }
        if (p.cls == wire::pkt_class::data) {
            data_datagram(p, now);
        } else if (p.cls == wire::pkt_class::heartbeat || p.cls == wire::pkt_class::confirmation) {
            if (p.answers() == inc_rx) {
                rwin.on_watermark(p.watermark());
            }
        }
    }

    void data_datagram(const wire::parsed& p, time_point now)
    {
        if (o.protocol != "on") {
            deliver(p.payload.data());
            return;
        }
        if (o.lock && o.form != "threads") { // in the threads form no lock is shared with the protocol thread
            const std::scoped_lock l(lock);
        }
        switch (rwin.classify(p.h.id)) {
            case receiver_window::verdict::stale:
                return;
            case receiver_window::verdict::duplicate:
                rwin.rearm(p.h.id, now);
                bump(rs.rx_dups, 1);
                return;
            case receiver_window::verdict::beyond: // not for this window: it is not eager
            case receiver_window::verdict::fresh:
                break;
        }
        if (!deliver(p.payload.data())) {
            bump(rs.rx_ring_full, 1);
            return;
        }
        rwin.accept(p.h.id, now);
    }

    bool confirm(time_point now, bool busy)
    {
        if (busy && o.conf_min != 0 && rwin.unsent() < o.conf_min) {
            return false;
        }
        if (o.form == "threads" && o.slow == "hold" && tail - consumed.load(std::memory_order_acquire) > o.ring / 2) {
            return false;
        }
        size_t used = 0, last = 0;
        const size_t capacity = (payload_size / 8) - 2;
        while (used < conf_max) {
            const auto entries = rwin.poll(now, capacity);
            if (entries.empty()) {
                break;
            }
            words.clear();
            for (const auto& e : entries) {
                words.push_back(e.word);
            }
            std::byte* s = conf.data() + used * dgram;
            const auto size = static_cast<uint32_t>((words.size() + 2) * 8);
            wire::encode_header(
                { .flags = static_cast<uint8_t>(wire::flag_service | wire::service_confirmation), .id = inc_tx, .size = size },
                std::span<std::byte, header_size>(s, header_size));
            wire::encode_confirmation({ s + header_size, size }, 0, inc_rx, words);
            wire::seal(std::span<std::byte, header_size>(s, header_size), { s + header_size, size }, o.checksum);
            used++;
            last = header_size + size;
            if (words.size() < capacity) {
                break;
            }
        }
        if (used == 0) {
            return false;
        }
        // full datagrams and a shorter last one are one message that the kernel cuts again
        size_t i = 0;
        while (i < used) {
            const size_t n = std::min<size_t>(used - i, o.segments);
            const size_t bytes = (n - 1) * dgram + (i + n == used ? last : dgram);
            out.add(conf.data() + i * dgram, bytes, dgram);
            i += n;
        }
        bump(rs.conf_datagrams, used);
        out.send(fd);
        return true;
    }

    void handle(rx_batch& b, time_point now)
    {
        uint64_t n = 0;
        b.for_each_datagram([&](std::span<const std::byte> d) {
            datagram(d, now);
            n++;
        });
        if (o.form == "threads") {
            published.store(tail, std::memory_order_release);
        }
        bump(rs.rx_datagrams, n);
        bump(rs.rx_calls, 1);
    }

    void protocol(thread_time& t)
    {
        uint64_t head = 0;
        t.start();
        while (!rs.stop_rx.load(std::memory_order_relaxed)) {
            time_point now = clk::now();
            rx_batch* b = batch[0].get();
            bool got = false;
            if (o.split_rx) {
                if (head != batch_tail.load(std::memory_order_acquire)) {
                    b = batch[head % batches].get();
                    got = true;
                }
            } else {
                got = b->receive(fd) > 0;
                t.lap(b_recv, got);
                now = clk::now();
            }
            if (got) {
                handle(*b, now);
                if (o.split_rx) {
                    batch_head.store(++head, std::memory_order_release);
                }
                t.lap(b_handle);
            }
            const bool sent = o.protocol == "on" && confirm(now, got);
            t.lap(b_confirm, sent);
            if (!got && !sent) {
                rest(o.idle == "sleep" && !o.split_rx, fd);
                t.lap(b_idle);
            }
        }
    }

    void drain(thread_time& t)
    {
        t.start();
        uint64_t filled = 0;
        while (!rs.stop_rx.load(std::memory_order_relaxed)) {
            if (filled - batch_head.load(std::memory_order_acquire) >= batches) {
                relax();
                t.lap(b_idle);
                continue;
            }
            if (batch[filled % batches]->receive(fd) <= 0) {
                t.lap(b_idle);
                continue;
            }
            batch_tail.store(++filled, std::memory_order_release);
            t.lap(b_recv);
        }
    }

    void application(thread_time& t)
    {
        uint64_t head = 0;
        t.start();
        while (!rs.stop_rx.load(std::memory_order_relaxed)) {
            const uint64_t upto = std::min(published.load(std::memory_order_acquire), head + 62);
            if (upto == head) {
                relax();
                t.lap(b_idle);
                continue;
            }
            for (; head < upto; head++) {
                if (o.lock) {
                    const std::scoped_lock l(lock);
                }
                if (o.heap) {
                    const mdp::buffer b = std::move(heap_ring[head & mask]);
                    consume(rs, b.data());
                } else if (o.rx_copy) {
                    const mdp::buffer b(std::span<const std::byte>(blocks.data() + (head & mask) * payload_size, payload_size));
                    consume(rs, b.data());
                } else {
                    consume(rs, blocks.data() + (head & mask) * payload_size);
                }
            }
            consumed.store(head, std::memory_order_release);
            t.lap(b_app);
        }
    }

    static constexpr size_t conf_max = 64;
    static constexpr size_t batches = 8;

    run_state& rs;
    const options& o;
    int fd;
    sockaddr_in peer;
    receiver_window rwin;
    std::vector<std::byte> conf = std::vector<std::byte>(conf_max * dgram);
    std::vector<uint64_t> words;
    tx_job out;
    counters inst, per_peer;
    std::mutex lock;
    uint64_t seen_data = 0;

    // delivery: a ring of blocks allocated once, or of heap buffers
    uint64_t mask;
    std::vector<std::byte> blocks;
    std::vector<mdp::buffer> heap_ring;
    uint64_t tail = 0, head_cache = 0; // the protocol thread's
    alignas(64) std::atomic<uint64_t> published{ 0 };
    alignas(64) std::atomic<uint64_t> consumed{ 0 };

    // split: batches filled by a drain thread
    std::vector<std::unique_ptr<rx_batch>> batch;
    alignas(64) std::atomic<uint64_t> batch_tail{ 0 };
    alignas(64) std::atomic<uint64_t> batch_head{ 0 };
};

// ---- a run -------------------------------------------------------------------------------------------------------------

struct snapshot
{
    clk::time_point t;
    uint64_t tsc = 0, delivered = 0, tx_calls = 0, tx_datagrams = 0, rx_calls = 0, rx_datagrams = 0, conf = 0;
    std::vector<std::array<uint64_t, b_count>> threads;
};

snapshot take(const run_state& rs, const std::deque<thread_time>& ts)
{
    snapshot s{ .t = clk::now(),
                .tsc = cycles(),
                .delivered = rs.ledger.first_arrivals(),
                .tx_calls = raw::get(rs.tx_calls),
                .tx_datagrams = raw::get(rs.tx_datagrams),
                .rx_calls = raw::get(rs.rx_calls),
                .rx_datagrams = raw::get(rs.rx_datagrams),
                .conf = raw::get(rs.conf_datagrams),
                .threads = {} };
    for (const auto& t : ts) {
        std::array<uint64_t, b_count> c{};
        for (unsigned b = 0; b < b_count; b++) {
            c[b] = raw::get(t.spent[b]);
        }
        s.threads.push_back(c);
    }
    return s;
}

void sleep_ns(int64_t ns)
{
    std::this_thread::sleep_for(std::chrono::nanoseconds(ns));
}

// Waits until `done()` holds, `limit` at most.
template<class F>
void wait_until(F done, std::chrono::seconds limit)
{
    const auto end = clk::now() + limit;
    while (!done() && clk::now() < end) {
        std::this_thread::sleep_for(std::chrono::milliseconds(1));
    }
}

double per(uint64_t a, uint64_t b)
{
    return static_cast<double>(a) / static_cast<double>(std::max<uint64_t>(1, b));
}

void write_config(raw::json& j, const options& o)
{
    j.begin("config")
        .kv("form", o.form)
        .kv("split_tx", o.split_tx)
        .kv("split_rx", o.split_rx)
        .kv("protocol", o.protocol)
        .kv("tx_copy", o.tx_copy)
        .kv("rx_view", o.rx_view)
        .kv("rx_copy", o.rx_copy)
        .kv("fill", o.fill)
        .kv("clock", o.clock)
        .kv("stats", o.stats)
        .kv("heap", o.heap)
        .kv("lock", o.lock)
        .kv("events", o.events)
        .kv("events_batch", o.events_batch)
        .kv("checksum", o.checksum)
        .kv("segments", o.segments)
        .kv("calls", o.calls)
        .kv("flight", o.flight)
        .kv("span", o.span)
        .kv("announce", o.announce)
        .kv("conf_min", o.conf_min)
        .kv("drop", o.drop)
        .kv("early", o.early)
        .kv("rto_ms", o.rto_ms)
        .kv("ring", o.ring)
        .kv("consume_ns", o.consume_ns)
        .kv("slow", o.slow)
        .kv("idle", o.idle)
        .kv("count", o.count)
        .kv("duration", o.duration)
        .kv("warmup", o.warmup)
        .kv("cpus", o.cpus)
        .kv("message_bytes", static_cast<uint64_t>(payload_size))
        .end();
}

int run(const options& o)
{
    const int64_t duration = raw::parse_duration_ns(o.duration), warmup = raw::parse_duration_ns(o.warmup);
    const std::vector<int> cpus = raw::parse_cpu_list(o.cpus);
    auto rs = std::make_unique<run_state>(o);
    sockaddr_in a_tx{}, a_rx{};
    const int fd_tx = make_socket(a_tx), fd_rx = make_socket(a_rx);
    auto tx = std::make_unique<tx_side>(*rs, fd_tx, a_rx);
    auto rx = std::make_unique<rx_side>(*rs, fd_rx, a_tx);

    std::deque<thread_time> times;
    std::vector<std::thread> threads;
    const auto spawn = [&](const char* name, size_t place, auto fn) {
        times.emplace_back();
        thread_time* t = &times.back();
        t->name = name;
        const int cpu = cpus.empty() ? -1 : cpus[std::min(place, cpus.size() - 1)];
        threads.emplace_back([t, cpu, fn] {
            if (cpu >= 0) {
                raw::pin_this_thread(cpu);
            }
            fn(*t);
        });
    };
    const clk::time_point started = clk::now();
    const uint64_t started_tsc = cycles();
    spawn("tx-protocol", 0, [&](thread_time& t) { tx->protocol(t); });
    spawn("rx-protocol", 1, [&](thread_time& t) { rx->protocol(t); });
    if (o.form == "threads") {
        spawn("tx-app", 2, [&](thread_time& t) { tx->application(t); });
        spawn("rx-app", 3, [&](thread_time& t) { rx->application(t); });
        if (o.split_tx) {
            spawn("tx-send", 4, [&](thread_time& t) { tx->transmitter(t); });
        }
        if (o.split_rx) {
            spawn("rx-drain", 5, [&](thread_time& t) { rx->drain(t); });
        }
    }

    // the window the rate and the time of the threads are read in: after the warm-up for --duration, or the whole of a
    // counted run
    snapshot s0{ .t = started, .tsc = started_tsc, .threads = {} };
    s0.threads.assign(times.size(), {});
    snapshot s1;
    if (o.count == 0) {
        sleep_ns(warmup);
        s0 = take(*rs, times);
        sleep_ns(duration);
        s1 = take(*rs, times);
        rs->stop_produce.store(true);
    }
    wait_until([&] { return rs->drained.load(); }, std::chrono::seconds(o.count == 0 ? 20 : 120));
    const uint64_t sent = rs->sent.load();
    if (o.protocol == "on") {
        wait_until([&] { return rs->ledger.first_arrivals() >= sent; }, std::chrono::seconds(2));
    } else {
        uint64_t before = 0; // nothing is sent again: wait until nothing arrives any more
        do {
            before = rs->ledger.first_arrivals();
            std::this_thread::sleep_for(std::chrono::milliseconds(100));
        } while (rs->ledger.first_arrivals() != before);
    }
    if (o.count != 0) {
        s1 = take(*rs, times);
    }
    rs->stop_tx.store(true);
    rs->stop_rx.store(true);
    for (auto& t : threads) {
        t.join();
    }

    const double window = std::chrono::duration<double>(s1.t - s0.t).count();
    const double hz = static_cast<double>(s1.tsc - s0.tsc) / window;
    const uint64_t messages = s1.delivered - s0.delivered;
    const bool checked = o.protocol == "on";
    const uint64_t damaged = rs->damaged.load(), timed_out = rs->timed_out.load();
    const bool all_once = rs->drained.load() && rs->ledger.complete(sent) && damaged == 0 && timed_out == 0;

    raw::json j;
    j.begin().kv("program", "raw_mdp");
    write_config(j, o);
    j.kv("window_s", window);
    j.begin("rates")
        .kv("messages_per_s", static_cast<double>(messages) / window)
        .kv("datagrams_per_send_call", per(s1.tx_datagrams - s0.tx_datagrams, s1.tx_calls - s0.tx_calls))
        .kv("datagrams_per_recv_call", per(s1.rx_datagrams - s0.rx_datagrams, s1.rx_calls - s0.rx_calls))
        .kv("confirmation_datagrams_per_message", per(s1.conf - s0.conf, messages))
        .end();
    j.begin("accounting")
        .kv("checked", checked)
        .kv("all_once", all_once)
        .kv("sent", sent)
        .kv("delivered", rs->ledger.first_arrivals())
        .kv("missing", rs->ledger.missing(sent))
        .kv("repeated", rs->ledger.repeated())
        .kv("foreign", rs->ledger.foreign())
        .kv("damaged", damaged)
        .kv("timed_out", timed_out)
        .kv("drained", rs->drained.load())
        .end();
    j.begin("loss")
        .kv("injected", rs->injected.load())
        .kv("socket_drops", socket_drops(fd_rx))
        .kv("resent_by_timer", rs->resent_timer.load())
        .kv("resent_early", rs->resent_early.load())
        .kv("duplicates_at_receiver", rs->rx_dups.load())
        .kv("delivery_ring_full", rs->rx_ring_full.load())
        .end();
    j.begin("threads");
    for (size_t k = 0; k < times.size(); k++) {
        std::array<uint64_t, b_count> spent{};
        uint64_t all = 0, busy = 0;
        for (unsigned b = 0; b < b_count; b++) {
            spent[b] = s1.threads[k][b] - s0.threads[k][b];
            all += spent[b];
            busy += b == b_idle ? 0 : spent[b];
        }
        const auto ns = [&](uint64_t c) {
            return static_cast<double>(c) / hz * 1e9 / static_cast<double>(std::max<uint64_t>(1, messages));
        };
        j.begin(times[k].name).kv("busy", per(busy, all)).kv("ns", ns(busy));
        for (unsigned b = b_app; b < b_count; b++) {
            j.kv(bucket_names[b], ns(spent[b]));
        }
        j.end();
    }
    j.end().end();
    raw::write_document(o.json, j.text());
    close(fd_tx);
    close(fd_rx);
    return checked && !all_once ? 1 : 0;
}

void add_options(CLI::App& app, options& o)
{
    app.add_option("--form", o.form, "inline: one thread a side; threads: an application thread and a protocol thread")
        ->check(CLI::IsMember({ "inline", "threads" }))
        ->capture_default_str();
    app.add_flag("--split-tx", o.split_tx, "threads: a thread that only calls sendmmsg");
    app.add_flag("--split-rx", o.split_rx, "threads: a thread that only calls recvmmsg");
    app.add_option("--protocol", o.protocol, "on, or off: header codec only, nothing kept or confirmed")
        ->check(CLI::IsMember({ "on", "off" }))
        ->capture_default_str();
    app.add_flag("--tx-copy", o.tx_copy, "the application's bytes are copied into the datagram slot");
    app.add_flag("--rx-view", o.rx_view, "inline: the message is read where it was received");
    app.add_flag("--rx-copy", o.rx_copy, "threads: the application copies each message into an owned buffer");
    app.add_option("--fill", o.fill, "stamp (8 bytes) or full (all of the message)")
        ->check(CLI::IsMember({ "stamp", "full" }))
        ->capture_default_str();
    app.add_option("--clock", o.clock, "a clock read a batch or a datagram")
        ->check(CLI::IsMember({ "batch", "datagram" }))
        ->capture_default_str();
    app.add_option("--stats", o.stats, "counters added a batch or a datagram")
        ->check(CLI::IsMember({ "batch", "datagram" }))
        ->capture_default_str();
    app.add_flag("--heap", o.heap, "an allocation a message on both sides");
    app.add_flag("--lock", o.lock, "an uncontended mutex a message on both sides");
    app.add_flag("--events", o.events, "a queued event a delivered message");
    app.add_flag("--events-batch", o.events_batch, "the same, queued once a read of confirmations");
    app.add_flag("--checksum", o.checksum, "CRC-32C of every datagram");
    app.add_option("--segments", o.segments, "datagrams to one UDP_SEGMENT message, 1 to 62")
        ->check(CLI::Range(1U, static_cast<unsigned>(max_gso_bytes / dgram)))
        ->capture_default_str();
    app.add_option("--calls", o.calls, "messages one sendmmsg carries")->check(CLI::Range(1U, 1024U))->capture_default_str();
    app.add_option("--flight", o.flight, "datagrams unconfirmed at most")->check(CLI::PositiveNumber)->capture_default_str();
    app.add_option("--span", o.span, "ids ahead of the watermark at most, a power of two")->capture_default_str();
    app.add_option("--announce", o.announce, "watermark sent every this many ids")->capture_default_str();
    app.add_option("--conf-min", o.conf_min, "send confirmations when this many wait, or when nothing comes");
    app.add_option("--drop", o.drop, "the receiver drops every Nth data datagram");
    app.add_option("--early", o.early, "send an id again when an id this much higher is confirmed");
    app.add_option("--rto-ms", o.rto_ms, "retransmission timeout, milliseconds")->capture_default_str();
    app.add_option("--ring", o.ring, "delivery ring, a power of two")->capture_default_str();
    app.add_option("--consume-ns", o.consume_ns, "time the consumer takes a message");
    app.add_option("--slow", o.slow, "threads, a full ring: hold confirmations above half, or drop")
        ->check(CLI::IsMember({ "hold", "drop" }))
        ->capture_default_str();
    app.add_option("--idle", o.idle, "a protocol thread with nothing to do")
        ->check(CLI::IsMember({ "spin", "sleep" }))
        ->capture_default_str();
    app.add_option("--count", o.count, "messages to send, then end (0: a window of --duration)");
    app.add_option("--duration", o.duration, "the window")->capture_default_str();
    app.add_option("--warmup", o.warmup, "before the window")->capture_default_str();
    app.add_option("--cpus", o.cpus, "CPUs of tx-protocol, rx-protocol, tx-app, rx-app, tx-send, rx-drain (none: not pinned)");
    app.add_option("--json", o.json, "write the document here (the standard output without it)");
}

} // namespace
} // namespace raw_mdp

namespace {

int parse_and_run(int argc, char** argv)
{
    CLI::App app{ "raw_mdp: one pair over the library's wire format and windows (docs/raw-programs.md)" };
    raw_mdp::options o;
    raw_mdp::add_options(app, o);
    CLI11_PARSE(app, argc, argv);
    if (o.protocol == "off" && o.form == "threads") {
        fprintf(stderr, "raw_mdp: --protocol off is a form of one thread a side\n");
        return 2;
    }
    if (!std::has_single_bit(o.span) || !std::has_single_bit(o.ring) || o.count >= raw_mdp::ledger_ids) {
        fprintf(stderr,
                "raw_mdp: --span and --ring are powers of two, --count is below %llu\n",
                static_cast<unsigned long long>(raw_mdp::ledger_ids));
        return 2;
    }
    return raw_mdp::run(o);
}

} // namespace

int main(int argc, char** argv)
{
    try {
        return parse_and_run(argc, argv);
    } catch (const std::exception& e) {
        fprintf(stderr, "raw_mdp: %s\n", e.what());
        return 2;
    }
}
