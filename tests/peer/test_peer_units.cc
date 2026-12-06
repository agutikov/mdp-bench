// The pieces of mdp_peer on their own: size and rate syntax, the test payload,
// the verifier's stream accounting, the table of what awaits its final event and
// the wait for room under --outstanding.
#include "check.h"

#include "id_table.h"
#include "options.h"
#include "payload.h"
#include "room_gate.h"
#include "summary.h"
#include "verifier.h"

#include "mdp/buffer.h"
#include "mdp/stats.h"

#include <glaze/glaze.hpp>

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstring>
#include <iterator>
#include <map>
#include <random>
#include <string>
#include <thread>

using namespace peer;

static bool throws(auto f)
{
    try {
        f();
    } catch (const std::invalid_argument&) {
        return true;
    }
    return false;
}

static void sizes()
{
    CHECK_EQ(parse_bytes("64"), 64u);
    CHECK_EQ(parse_bytes("1KiB"), 1024u);
    CHECK_EQ(parse_bytes("4MiB"), 4u << 20);
    CHECK(throws([] { parse_bytes("1XB"); }));
    CHECK(throws([] { parse_bytes("0"); }));
    CHECK(throws([] { parse_bytes("5GiB"); }));

    std::mt19937_64 rng(1);
    auto fixed = size_spec::parse("1KiB");
    CHECK_EQ(fixed.sample(rng), 1024u);
    CHECK_EQ(fixed.min(), 1024u);
    CHECK_EQ(fixed.max(), 1024u);

    auto list = size_spec::parse("64,1KiB,4MiB");
    CHECK_EQ(list.min(), 64u);
    CHECK_EQ(list.max(), 4u << 20);
    int seen[3] = {};
    for (int i = 0; i < 600; i++) {
        uint64_t v = list.sample(rng);
        CHECK(v == 64 || v == 1024 || v == (4u << 20));
        seen[v == 64 ? 0 : v == 1024 ? 1 : 2]++;
    }
    CHECK(seen[0] > 100 && seen[1] > 100 && seen[2] > 100);

    auto range = size_spec::parse("100-200");
    for (int i = 0; i < 200; i++) {
        uint64_t v = range.sample(rng);
        CHECK(v >= 100 && v <= 200);
    }
    CHECK(throws([] { size_spec::parse("200-100"); }));

    auto mix = size_spec::parse("64:90,1MiB:10");
    int big = 0;
    for (int i = 0; i < 2000; i++) {
        big += mix.sample(rng) == (1u << 20);
    }
    CHECK(big > 140 && big < 260);
    CHECK(mix.mean() > 100000 && mix.mean() < 110000);
    CHECK(throws([] { size_spec::parse("64:90,1KiB"); }));
    CHECK(throws([] { size_spec::parse("64:0"); }));

    // The same seed gives the same sequence.
    std::mt19937_64 a(9), b(9);
    for (int i = 0; i < 100; i++) {
        CHECK_EQ(mix.sample(a), mix.sample(b));
    }
}

static void fault_rules()
{
    using A = mdp::fault_action;
    auto r = parse_fault_rule("drop@3");
    CHECK(r.action == A::drop && r.first == 3 && r.count == 1 && r.period == 0 && r.delay.count() == 0);
    r = parse_fault_rule("drop@4x3");
    CHECK(r.first == 4 && r.count == 3 && r.period == 0);
    r = parse_fault_rule("DROP@5/5");
    CHECK(r.first == 5 && r.count == 1 && r.period == 5);
    r = parse_fault_rule("dup@3/3");
    CHECK(r.action == A::duplicate && r.first == 3 && r.period == 3);
    r = parse_fault_rule("delay@2x2/7+100ms");
    CHECK(r.action == A::delay && r.first == 2 && r.count == 2 && r.period == 7 && r.delay.count() == 100'000);
    CHECK(throws([] { parse_fault_rule("drop"); }));
    CHECK(throws([] { parse_fault_rule("lose@3"); }));
    CHECK(throws([] { parse_fault_rule("drop@0"); }));
    CHECK(throws([] { parse_fault_rule("drop@x"); }));
    CHECK(throws([] { parse_fault_rule("drop@3x0"); }));
    CHECK(throws([] { parse_fault_rule("drop@3x4/2"); })); // the run is longer than the period
    CHECK(throws([] { parse_fault_rule("delay@2"); }));    // a delay needs its time
    CHECK(throws([] { parse_fault_rule("drop@3+1s/4"); }));
}

static void rates()
{
    CHECK_EQ(rate_spec::parse("max").messages_per_second(100, nullptr), 0.0);
    CHECK_EQ(rate_spec::parse("1000msg/s").messages_per_second(100, nullptr), 1000.0);
    CHECK_EQ(rate_spec::parse("50kmsg/s").messages_per_second(100, nullptr), 50000.0);
    CHECK_EQ(rate_spec::parse("800kbps").messages_per_second(100, nullptr), 1000.0);
    CHECK_EQ(rate_spec::parse("10Gbps").messages_per_second(125, nullptr), 1e7);
    auto ref = rate_spec::parse("4000msg/s");
    CHECK_EQ(rate_spec::parse("25%").messages_per_second(100, &ref), 1000.0);
    CHECK(throws([] { rate_spec::parse("25%").messages_per_second(100, nullptr); }));
    CHECK(throws([] { rate_spec::parse("fast"); }));
    CHECK(throws([] { rate_spec::parse("0msg/s"); }));
    CHECK_EQ(parse_duration_ns("500ms"), 500'000'000);
    CHECK_EQ(parse_duration_ns("2s"), 2'000'000'000);
    CHECK_EQ(parse_duration_ns("1m"), 60'000'000'000);
    CHECK(throws([] { parse_duration_ns("5h"); }));
}

static mdp::buffer message(payload::kind k, uint32_t src, uint64_t seq, size_t size, bool verify = true)
{
    mdp::buffer b(size);
    payload::header h;
    h.k = k;
    h.src = src;
    h.seq = seq;
    h.send_ts = 12345 + seq;
    payload::build(b.span(), h, verify);
    return b;
}

static void payloads()
{
    // CRC-32 of "123456789" is the check value of the standard.
    const char* s = "123456789";
    CHECK_EQ(payload::crc32(0, std::span<const std::byte>(reinterpret_cast<const std::byte*>(s), 9)), 0xCBF43926u);

    for (size_t size : { payload::header_size, payload::header_size + 1, size_t(64), size_t(1000), size_t(4099) }) {
        auto m = message(payload::kind::data, 7, 42, size);
        payload::header h;
        CHECK(payload::check(m.cspan(), true, h) == payload::problem::none);
        CHECK(h.src == 7 && h.seq == 42 && h.size == size && h.k == payload::kind::data && h.send_ts == 12387);
        // every single bit flip is caught
        for (size_t bit = 0; bit < size * 8; bit += (size > 200 ? 37 : 1)) {
            mdp::buffer c(m.cspan());
            c.data()[bit / 8] ^= std::byte(1u << (bit % 8));
            payload::header g;
            CHECK(payload::check(c.cspan(), true, g) != payload::problem::none);
        }
    }
    auto m = message(payload::kind::data, 1, 1, 100);
    payload::header h;
    CHECK(payload::check(m.cspan().first(55), true, h) == payload::problem::too_short);
    CHECK(payload::check(m.cspan().first(99), true, h) == payload::problem::bad_size);
    // without verification only the header is looked at
    auto u = message(payload::kind::data, 1, 1, 100, false);
    CHECK(payload::check(u.cspan(), false, h) == payload::problem::none);
    CHECK(payload::check(u.cspan(), true, h) != payload::problem::none);
    // the fill depends on source and sequence
    auto a = message(payload::kind::data, 1, 1, 200), b = message(payload::kind::data, 1, 2, 200);
    CHECK(std::memcmp(a.data() + 60, b.data() + 60, 100) != 0);
}

static void streams()
{
    verifier v(true);
    payload::header h;
    auto feed = [&](uint32_t src, uint64_t seq, size_t size = 100, payload::kind k = payload::kind::data) {
        auto m = message(k, src, seq, size);
        return v.check(src, m.cspan(), h);
    };
    CHECK(feed(1, 1) == verdict::ok);
    CHECK(feed(1, 3) == verdict::ok); // out of order
    CHECK(feed(1, 3) == verdict::duplicate);
    CHECK(feed(1, 1) == verdict::duplicate);
    CHECK(feed(2, 1) == verdict::ok); // another source
    auto t = v.totals();
    CHECK_EQ(t.ok, 3u);
    CHECK_EQ(t.duplicates, 2u);
    CHECK_EQ(v.streams().at({ 1, 0 }).missing(), 1u); // seq 2

    CHECK(feed(1, 2) == verdict::ok);
    CHECK_EQ(v.streams().at({ 1, 0 }).missing(), 0u);
    CHECK(!v.complete(1)); // nobody announced the end yet

    // end of stream: the announced count is the truth
    {
        mdp::buffer e(payload::header_size);
        payload::header eh;
        eh.k = payload::kind::eos;
        eh.src = 1;
        eh.ref_seq = 5;
        payload::build(e.span(), eh, true);
        CHECK(v.check(1, e.cspan(), h) == verdict::control);
        CHECK(!v.complete(1));
        CHECK_EQ(v.streams().at({ 1, 0 }).missing(), 2u);
        CHECK(feed(1, 5) == verdict::ok);
        CHECK(feed(1, 4) == verdict::ok);
        CHECK(v.complete(1));
        CHECK(!v.complete(2));                  // source 2 never ended
        CHECK(feed(1, 6) == verdict::mismatch); // beyond the announced end
    }
    // a damaged message is a mismatch and stands for one missing message
    {
        auto m = message(payload::kind::data, 3, 1, 100);
        m.data()[70] ^= std::byte(1);
        CHECK(v.check(3, m.cspan(), h) == verdict::mismatch);
    }
    // a peer changing its source number
    verifier w(true);
    auto m1 = message(payload::kind::data, 1, 1, 100), m2 = message(payload::kind::data, 2, 1, 100);
    CHECK(w.check(5, m1.cspan(), h) == verdict::ok);
    CHECK(w.check(5, m2.cspan(), h) == verdict::mismatch);
    // responses are a stream of their own
    CHECK(w.check(5, message(payload::kind::response, 1, 1, 100).cspan(), h) == verdict::ok);
    // a repeated end marker
    verifier x(true);
    mdp::buffer e(payload::header_size);
    payload::header eh;
    eh.k = payload::kind::eos;
    eh.src = 9;
    payload::build(e.span(), eh, true);
    CHECK(x.check(1, e.cspan(), h) == verdict::control);
    CHECK(x.check(1, e.cspan(), h) == verdict::duplicate);
}

// The summary document: every field is written under its own name, in the order of the field list, and reads back into the
// same value (a number that is not finite is written as 0); written again from what was read it is the same text.
static void set_field(uint64_t& v, int i)
{
    v = 1'000'003ull * static_cast<uint64_t>(i) + 7;
}
static void set_field(double& v, int i)
{
    v = i + 0.1 * (i % 7) + 0.0625;
}
static void set_field(std::string& v, int i)
{
    v = "text \"" + std::to_string(i) + "\" \\ \t, ;";
}
static void set_field(bool& v, int i)
{
    v = i % 2 == 0;
}

struct source_doc
{
    std::vector<source_row> sources;
};

static void summary_round_trip()
{
    summary s;
    int n = 0;
#define X(name, type, unit, scope, desc) set_field(s.name, ++n);
    MDP_PEER_SUMMARY_FIELDS(X)
#undef X
    std::vector<source_row> rows(2);
    rows[0] = { 3, "data", 400, 1638400, 2, 1, 403, true, "00ff00ff00ff00ff" };
    rows[1] = { 4, "response", 5, 20480, 0, 0, 0, false, "" };
    mdp::stats st;
    st.peer_count = 0;
    std::string stats_json = mdp::stats_to_json(st);
    std::string json = summary_to_json(s, rows, stats_json);

    // the keys are those of the field list, once each, in its order, then the sources and the statistics
    size_t at = 0;
    int fields = 0;
#define X(name, type, unit, scope, desc)                                                                                       \
    {                                                                                                                          \
        size_t p = json.find("\"" #name "\":", at);                                                                            \
        CHECK(p != std::string::npos && p >= at);                                                                              \
        at = p == std::string::npos ? at : p + 1;                                                                              \
        fields++;                                                                                                              \
    }
    MDP_PEER_SUMMARY_FIELDS(X)
#undef X
    CHECK(fields > 100);
    CHECK(json.find("\"sources\":", at) != std::string::npos);
    CHECK(json.find("\"stats\":" + stats_json) != std::string::npos);

    summary back;
    constexpr glz::opts lenient{ .error_on_unknown_keys = false };
    CHECK(!glz::read<lenient>(back, json));
    source_doc doc;
    CHECK(!glz::read<lenient>(doc, json));
#define X(name, type, unit, scope, desc) CHECK_EQ(back.name, s.name);
    MDP_PEER_SUMMARY_FIELDS(X)
#undef X
    CHECK_EQ(doc.sources.size(), rows.size());
    for (size_t i = 0; i < rows.size() && i < doc.sources.size(); i++) {
        CHECK_EQ(doc.sources[i].src, rows[i].src);
        CHECK_EQ(doc.sources[i].stream, rows[i].stream);
        CHECK_EQ(doc.sources[i].received, rows[i].received);
        CHECK_EQ(doc.sources[i].bytes, rows[i].bytes);
        CHECK_EQ(doc.sources[i].duplicates, rows[i].duplicates);
        CHECK_EQ(doc.sources[i].missing, rows[i].missing);
        CHECK_EQ(doc.sources[i].announced, rows[i].announced);
        CHECK_EQ(doc.sources[i].ended, rows[i].ended);
        CHECK_EQ(doc.sources[i].digest, rows[i].digest);
    }
    CHECK_EQ(summary_to_json(back, doc.sources, stats_json), json);

    // not finite: written as 0
    summary bad = s;
    bad.msgs_per_s = std::nan("");
    bad.rtt_us_p99 = INFINITY;
    summary zero;
    CHECK(!glz::read<lenient>(zero, summary_to_json(bad, rows, stats_json)));
    CHECK_EQ(zero.msgs_per_s, 0.0);
    CHECK_EQ(zero.rtt_us_p99, 0.0);
    CHECK_EQ(zero.rtt_us_p50, s.rtt_us_p50);

    // the one-row CSV has the same fields in the same order
    std::string header = summary_csv_header();
    CHECK(header.rfind("schema,tool,profile,", 0) == 0);
    CHECK_EQ(static_cast<int>(std::count(header.begin(), header.end(), ',')) + 1, fields);
}

// A sequence in a table of four slots: where each number goes.
static void id_table_slots()
{
    id_table<int> t(4);
    CHECK(t.insert(1, 10));
    CHECK(t.insert(2, 20));
    CHECK(t.take(2) == 20);
    CHECK(t.insert(3, 30) && t.take(3) == 30);
    CHECK(t.insert(4, 40) && t.take(4) == 40);
    CHECK_EQ(t.size(), 1u);
    CHECK(t.insert(5, 50)); // meets 1 with one slot of four in use: 1 goes to the overflow map
    CHECK_EQ(t.overflow_size(), 1u);
    CHECK_EQ(t.capacity(), 4u);
    CHECK(t.insert(6, 60));
    CHECK(t.insert(7, 70));
    CHECK(t.insert(9, 90)); // meets 5 with three in use: the capacity is doubled
    CHECK_EQ(t.capacity(), 8u);
    CHECK_EQ(t.overflow_size(), 1u);
    CHECK_EQ(t.size(), 5u);
    CHECK(!t.insert(1, 11)); // present, in the overflow map
    CHECK(!t.insert(9, 91)); // present, in a slot
    CHECK(t.take(1) == 10);
    CHECK(!t.take(1));
    CHECK(!t.take(13)); // meets 5, not it
    CHECK(!t.take(0));
    CHECK(t.insert(0, 7)); // the number that marks a free slot is an entry like any other
    CHECK(t.take(0) == 7);
    CHECK(t.take(5) == 50 && t.take(6) == 60 && t.take(7) == 70 && t.take(9) == 90);
    CHECK_EQ(t.size(), 0u);

    // an older number that arrives at a taken slot goes to the overflow map itself
    id_table<int> u(4);
    CHECK(u.insert(10, 1));
    CHECK(u.insert(2, 2));
    CHECK_EQ(u.overflow_size(), 1u);
    CHECK(u.take(2) == 2 && u.take(10) == 1);
}

// Against std::map: numbers that count up and some out of order, takes of new, old and absent ones, so that some stay
// for long, in phases that fill and drain the table.
static void id_table_against_map()
{
    std::mt19937_64 rng(7);
    id_table<uint64_t> t(4);
    std::map<uint64_t, uint64_t> ref;
    uint64_t next = 1;
    size_t peak = 0, overflow_peak = 0, differences = 0;
    for (int step = 0; step < 200000; step++) {
        const uint64_t inserts = (step / 5000) % 2 == 0 ? 60 : 40;
        if (rng() % 100 < inserts) {
            const uint64_t id = (rng() % 50 == 0 && next > 200) ? next - (rng() % 200) : next++;
            const uint64_t v = rng();
            differences += t.insert(id, v) != ref.emplace(id, v).second ? 1u : 0u;
        } else {
            uint64_t id = next + 5; // absent
            const uint64_t how = rng() % 100;
            if (!ref.empty() && how < 60) {
                auto it = ref.rbegin();
                std::advance(it, static_cast<long>(rng() % std::min<size_t>(ref.size(), 32)));
                id = it->first;
            } else if (!ref.empty() && how < 90) {
                const auto it = ref.lower_bound(rng() % next);
                id = it == ref.end() ? ref.begin()->first : it->first;
            } else if (how < 95) {
                id = rng() % next;
            }
            const auto got = t.take(id);
            const auto it = ref.find(id);
            differences += got.has_value() != (it != ref.end()) || (got && *got != it->second) ? 1u : 0u;
            if (it != ref.end()) {
                ref.erase(it);
            }
        }
        differences += t.size() != ref.size() ? 1u : 0u;
        peak = std::max(peak, ref.size());
        overflow_peak = std::max(overflow_peak, t.overflow_size());
        differences += t.capacity() > std::max<size_t>(4, 4 * peak) ? 1u : 0u;
    }
    for (const auto& [id, v] : ref) {
        differences += t.take(id) != v ? 1u : 0u;
    }
    CHECK_EQ(differences, 0u);
    CHECK_EQ(t.size(), 0u);
    CHECK(peak > 100 && overflow_peak > 10 && t.capacity() > 64); // the run reached growth and the overflow map
}

// One number that stays while a million others come and go: one overflow entry, a table that does not grow.
static void id_table_one_stays()
{
    id_table<int> t;
    CHECK(t.insert(1, 1));
    for (uint64_t id = 2; id < 1000000; id++) {
        t.insert(id, 0);
        t.take(id);
    }
    CHECK_EQ(t.capacity(), id_table<int>::initial_slots);
    CHECK_EQ(t.overflow_size(), 1u);
    CHECK(t.take(1) == 1);
}

// The release of one thread against the wait of another, with a safety timeout no test waits for: a wake-up that got
// lost would leave the waiter asleep until the test's own time limit.
static void gate_no_lost_wakeup()
{
    room_gate gate{ std::chrono::hours(1) };
    constexpr int handoffs = 100000;
    std::atomic<int> taken{ 0 };
    std::thread releaser([&] {
        for (int i = 1; i <= handoffs; i++) {
            while (taken.load() < i) {
                std::this_thread::yield();
            }
            gate.release();
        }
    });
    int with_room = 0;
    for (int i = 1; i <= handoffs; i++) {
        gate.take();
        taken.store(i);
        with_room += gate.await(1, 0, [] { return false; }) ? 1 : 0;
    }
    releaser.join();
    CHECK_EQ(with_room, handoffs);
    CHECK_EQ(gate.count(), 0);
}

// The other ends of the wait: given up and woken, and the end of the time.
static void gate_other_ends()
{
    room_gate gate{ std::chrono::hours(1) };
    gate.take();
    gate.take();
    CHECK(gate.await(3, 0, [] { return false; })); // room already
    for (int i = 0; i < 1000; i++) {
        std::atomic<bool> stop{ false };
        std::atomic<bool> room{ true };
        std::thread waiter([&] { room = gate.await(2, 0, [&] { return stop.load(); }); });
        stop = true;
        gate.wake();
        waiter.join();
        CHECK(!room);
    }
    const auto now = std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now().time_since_epoch());
    CHECK(!gate.await(2, (now + std::chrono::milliseconds(20)).count(), [] { return false; }));
    CHECK(!gate.await(2, 1, [] { return false; })); // an end in the past
    // a short safety timeout alone does not end a wait: it looks again and sleeps on
    room_gate looking{ std::chrono::microseconds(100) };
    looking.take();
    int looks = 0;
    CHECK(!looking.await(1, 0, [&] { return ++looks > 5; }));
    CHECK_EQ(looks, 6);
}

int main()
{
    sizes();
    fault_rules();
    rates();
    payloads();
    streams();
    summary_round_trip();
    id_table_slots();
    id_table_against_map();
    id_table_one_stays();
    gate_no_lost_wakeup();
    gate_other_ends();
    return CHECK_RESULT();
}
