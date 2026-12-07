// invariance_driver: seeded scenarios of two contexts in one process, held to the reference of every delivery test
// (tests/oracle/oracle.h of mdp), whose result tools/invariance/equal.py compares between two builds.
//
// Each build compiles its own copy against its own library, so the comparison holds across changes of the API: what is
// printed names outcomes, not events. Per scenario:
//
//     begin NAME
//     same KEY VALUE        what two equivalent builds print alike
//     info KEY VALUE        counts that depend on timing: shown, not compared
//     problem TEXT          a condition that did not hold
//     end NAME ok|failed
//
// Usage: invariance_driver [--list] [--messages N] [NAME...]. Exit status 0 every scenario held, 1 otherwise, 2 usage.
#include "lossy_harness.h"

#include "mdp/config.h"
#include "mdp/context.h"
#include "mdp/filter.h"
#include "mdp/messages.h"

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <format>
#include <functional>
#include <map>
#include <mutex>
#include <set>
#include <sstream>
#include <string>
#include <thread>
#include <tuple>
#include <vector>

using namespace std::chrono_literals;

namespace {

constexpr auto no_progress_limit = 15s; // a wait ends when nothing it counts has moved for this long

uint64_t tag_of(std::span<const std::byte> p)
{
    uint64_t tag = 0;
    for (size_t i = 0; i < 8 && i < p.size(); i++) {
        tag |= static_cast<uint64_t>(static_cast<uint8_t>(p[i])) << (8 * i);
    }
    return tag;
}

// Waits until `done()`; false when `count()` stood still for no_progress_limit first.
bool wait_progress(const std::function<bool()>& done, const std::function<uint64_t()>& count)
{
    uint64_t seen = count();
    auto moved = std::chrono::steady_clock::now();
    while (!done()) {
        std::this_thread::sleep_for(2ms);
        const uint64_t now = count();
        if (now != seen) {
            seen = now;
            moved = std::chrono::steady_clock::now();
        } else if (std::chrono::steady_clock::now() - moved > no_progress_limit) {
            return false;
        }
    }
    return true;
}

// What one scenario prints.
struct report
{
    std::vector<std::string> same, info, problems;
    void keep(const std::string& key, const auto& value) { same.push_back(std::format("{} {}", key, value)); }
    void note(const std::string& key, const auto& value) { info.push_back(std::format("{} {}", key, value)); }
    void need(bool held, const std::string& what)
    {
        if (!held) {
            problems.push_back(what);
        }
    }
    void oracle(const oracle::reliable_channel& o, bool quiesced)
    {
        const auto found = o.verify(quiesced);
        if (!found.empty()) {
            problems.push_back(std::format("oracle: {} (+{} more)", found.front(), found.size() - 1));
        }
    }
};

// The receiving application: every message, by its tag, held to the oracle.
class consumer
{
public:
    consumer(mdp::context& c, oracle::reliable_channel& o, const lossy::test_case& tc, int threads) : c_(c), o_(o), tc_(tc)
    {
        for (int t = 0; t < threads; t++) {
            threads_.emplace_back([this] { run(); });
        }
    }
    ~consumer() { finish(); }
    consumer(const consumer&) = delete;
    consumer& operator=(const consumer&) = delete;

    void finish()
    {
        stop_ = true;
        for (auto& t : threads_) {
            if (t.joinable()) {
                t.join();
            }
        }
    }
    size_t count() const { return count_.load(); }
    size_t damaged() const { return damaged_.load(); }
    std::set<uint64_t> ids() const
    {
        std::scoped_lock l(m_);
        return ids_;
    }
    std::set<uint64_t> tags() const
    {
        std::scoped_lock l(m_);
        std::set<uint64_t> r;
        for (const auto& e : got_) {
            r.insert(std::get<0>(e));
        }
        return r;
    }
    size_t count_above(uint64_t tag) const
    {
        std::scoped_lock l(m_);
        return static_cast<size_t>(std::ranges::count_if(got_, [&](const auto& e) { return std::get<0>(e) > tag; }));
    }
    // A digest of the delivered set above a tag: tag, size and payload of every message, in the order of the tags.
    std::string digest(uint64_t above = 0) const
    {
        std::scoped_lock l(m_);
        auto sorted = got_;
        std::erase_if(sorted, [&](const auto& e) { return std::get<0>(e) <= above; });
        std::ranges::sort(sorted);
        std::string text;
        for (const auto& [tag, size, hash] : sorted) {
            text += std::format("{}:{}:{:016x};", tag, size, hash);
        }
        return std::format("{:016x}", oracle::fnv(std::as_bytes(std::span(text))));
    }

private:
    void run()
    {
        std::vector<mdp::received_message> in;
        while (!stop_) {
            in.clear();
            c_.receive(in, 32, 20ms);
            for (auto& m : in) {
                const auto p = m.payload.cspan();
                if (!lossy::payload_ok(p, tc_.max_size, tc_.fixed_size)) {
                    damaged_++;
                }
                o_.received(0, m.id, p);
                {
                    std::scoped_lock l(m_);
                    got_.emplace_back(tag_of(p), p.size(), oracle::fnv(p));
                    ids_.insert(m.id);
                }
                count_++;
                if (tc_.consumer_delay_us != 0) {
                    std::this_thread::sleep_for(std::chrono::microseconds(tc_.consumer_delay_us));
                }
            }
        }
    }

    mdp::context& c_;
    oracle::reliable_channel& o_;
    const lossy::test_case& tc_;
    std::atomic<bool> stop_{ false };
    std::atomic<size_t> count_{ 0 }, damaged_{ 0 };
    mutable std::mutex m_;
    std::vector<std::tuple<uint64_t, size_t, uint64_t>> got_;
    std::set<uint64_t> ids_;
    std::vector<std::thread> threads_;
};

// The outcomes of the sender's messages, from its events: one per message id.
class outcomes
{
public:
    outcomes(mdp::context& c, oracle::reliable_channel& o) : c_(c), o_(o), t_([this] { run(); }) {}
    ~outcomes() { finish(); }
    outcomes(const outcomes&) = delete;
    outcomes& operator=(const outcomes&) = delete;

    void finish()
    {
        stop_ = true;
        if (t_.joinable()) {
            t_.join();
        }
    }
    std::set<uint64_t> of(mdp::event_type type) const
    {
        std::scoped_lock l(m_);
        const auto it = by_type_.find(type);
        return it == by_type_.end() ? std::set<uint64_t>{} : it->second;
    }
    size_t confirmed() const { return of(mdp::event_type::delivered).size(); }
    // Messages with a final outcome.
    size_t ended() const
    {
        return confirmed() + of(mdp::event_type::timeout).size() + of(mdp::event_type::refused_by_peer).size() +
               of(mdp::event_type::peer_restarted).size() + of(mdp::event_type::datagram_exceeds_mtu).size();
    }
    size_t twice() const { return twice_.load(); }
    void keep(report& r) const
    {
        r.keep("confirmed", confirmed());
        r.keep("timed_out", of(mdp::event_type::timeout).size());
        r.keep("refused", of(mdp::event_type::refused_by_peer).size());
        r.keep("restarted", of(mdp::event_type::peer_restarted).size());
        r.keep("beyond_mtu", of(mdp::event_type::datagram_exceeds_mtu).size());
    }

private:
    void run()
    {
        std::vector<mdp::event> ev;
        while (!stop_) {
            ev.clear();
            c_.poll_events(ev, 4096, 20ms);
            for (const auto& e : ev) {
                std::scoped_lock l(m_);
                twice_ += by_type_[e.type].insert(e.id).second ? 0 : 1;
                if (e.type == mdp::event_type::timeout) {
                    o_.timed_out(0, e.id);
                }
            }
        }
    }

    mdp::context& c_;
    oracle::reliable_channel& o_;
    std::atomic<bool> stop_{ false };
    std::atomic<size_t> twice_{ 0 };
    mutable std::mutex m_;
    std::map<mdp::event_type, std::set<uint64_t>> by_type_;
    std::thread t_;
};

// Sends messages of the tags [first, last] from `threads` threads, waiting out a full queue; stops when `halt` is set or
// the context takes no more. Returns the ids accepted.
std::set<uint64_t> send_tags(mdp::context& a,
                             mdp::peer_id peer,
                             oracle::reliable_channel& o,
                             const lossy::test_case& tc,
                             uint64_t first,
                             uint64_t last,
                             int threads,
                             std::atomic<size_t>& accepted,
                             const std::atomic<bool>& halt)
{
    std::atomic<uint64_t> next{ first };
    std::mutex m;
    std::set<uint64_t> ids;
    std::vector<std::thread> pool;
    for (int t = 0; t < threads; t++) {
        pool.emplace_back([&] {
            for (uint64_t tag = next++; tag <= last && !halt; tag = next++) {
                const mdp::buffer p = lossy::make_payload(tag, tc.max_size, tc.fixed_size);
                while (!halt) {
                    const mdp::sent_message r = a.send(peer, p.cspan());
                    if (r.status == mdp::send_status::ok) {
                        o.sent(0, r.id, p.cspan());
                        {
                            std::scoped_lock l(m);
                            ids.insert(r.id);
                        }
                        accepted++;
                        break;
                    }
                    if (r.status != mdp::send_status::queue_full) {
                        return;
                    }
                    std::this_thread::sleep_for(1ms);
                }
            }
        });
    }
    for (auto& t : pool) {
        t.join();
    }
    return ids;
}

mdp::loss_filter_config faults_of(const lossy::test_case& tc, uint64_t seed)
{
    mdp::loss_filter_config f;
    f.tx_drop = tc.loss;
    f.tx_duplicate = f.rx_duplicate = tc.duplicate / 2;
    f.tx_reorder = f.rx_reorder = tc.reorder / 2;
    f.max_reorder_delay = 20ms;
    f.seed = seed;
    return f;
}

// The keys of MDP_INVARIANCE_CONFIG (key=value, separated by ;) on top of `cfg`: a setting of the build under test
// (tools/invariance/equal.py --test-config). Callbacks and hooks have no string form and are kept.
mdp::config with_test_keys(const mdp::config& cfg)
{
    const char* text = std::getenv("MDP_INVARIANCE_CONFIG");
    if (text == nullptr) {
        return cfg;
    }
    std::map<std::string, std::string> keys = cfg.to_dict();
    std::istringstream in(text);
    for (std::string item; std::getline(in, item, ';');) {
        const size_t eq = item.find('=');
        if (eq != std::string::npos) {
            keys[item.substr(0, eq)] = item.substr(eq + 1);
        }
    }
    mdp::config out = mdp::config::from_dict(keys);
    out.listen = cfg.listen;
    out.filter = cfg.filter;
    out.mtu_source = cfg.mtu_source;
    out.log.logger = cfg.log.logger;
    out.on_error = cfg.on_error;
    out.on_peer_evicted = cfg.on_peer_evicted;
    out.on_peer_restarted = cfg.on_peer_restarted;
    return out;
}

// The configuration of the delivery tests (lossy_harness.h), quiet: these runs make the library warn by design.
mdp::config node(const lossy::test_case& tc, uint64_t side, mdp::loss_filter& filter, size_t rx_queue)
{
    mdp::config cfg = lossy::node_config(tc, side, filter, rx_queue);
    cfg.log.level = mdp::parse_log_level("error");
    return with_test_keys(cfg);
}

void filter_counts(report& r, const mdp::loss_filter& a, const mdp::loss_filter& b)
{
    r.note("filter_dropped", a.tx_counts().dropped + b.tx_counts().dropped);
    r.need(a.tx_counts().seen > 0, "the sender's filter saw nothing");
}

// Every message sent is received once and confirmed.
void transfer(const lossy::test_case& tc, report& r)
{
    mdp::loss_filter fa(faults_of(tc, tc.seed * 2)), fb(faults_of(tc, tc.seed * 2 + 1));
    mdp::context a(node(tc, 0, fa, 100000));
    mdp::context b(node(tc, 1, fb, tc.rx_queue));
    a.start();
    b.start();
    const mdp::peer_id pb = a.connect(b.local_endpoint());
    (void)b.connect(a.local_endpoint());
    oracle::reliable_channel o;
    consumer got(b, o, tc, tc.consumer_threads);
    outcomes out(a, o);
    std::atomic<size_t> accepted{ 0 };
    const std::atomic<bool> halt{ false };
    const auto n = static_cast<size_t>(tc.messages);
    send_tags(a, pb, o, tc, 1, n, tc.sender_threads, accepted, halt);
    const bool all =
        wait_progress([&] { return got.count() >= n && out.ended() >= n; }, [&] { return got.count() + out.ended(); });
    r.need(all,
           std::format("not everything arrived and was reported: {} received, {} outcomes of {}", got.count(), out.ended(), n));
    std::this_thread::sleep_for(100ms); // a duplicate or a late report would come now
    const auto st = a.stats_snapshot();
    r.need(a.stop(5s) && b.stop(5s), "a stop did not complete");
    got.finish();
    out.finish();
    r.oracle(o, true);
    r.need(got.damaged() == 0, std::format("{} payloads differ from what their tag gives", got.damaged()));
    r.need(out.twice() == 0, std::format("{} events came twice", out.twice()));
    r.keep("accepted", accepted.load());
    r.keep("received", got.count());
    r.keep("delivered_digest", got.digest());
    out.keep(r);
    r.need(out.confirmed() == n, std::format("{} of {} confirmed", out.confirmed(), n));
    r.note("retransmissions_data", st.counters.retransmissions_data);
    filter_counts(r, fa, fb);
}

mdp::config restart_config(uint16_t port)
{
    mdp::config cfg = mdp::config::from_string("packet_retransmission_timeout=20ms\n"
                                               "peer_heartbeat_delay=20ms\n"
                                               "retransmission_retry_limit=80\n"
                                               "log_level=error\n");
    cfg.listen = mdp::resolve("127.0.0.1", std::to_string(port));
    return with_test_keys(cfg);
}

uint16_t free_port()
{
    mdp::context probe(restart_config(0));
    return probe.local_endpoint().port();
}

// The receiver runs twice on one address. With `pending`: the first run stops taking data and then falls silent while the
// sender has messages without confirmation; they end as peer_restarted (outcome unknown). The first run never has them;
// the second may get some of them, by a retransmission that goes out before the sender hears of the restart, as the
// moment has it: what is compared of the second run is what was sent after the restart was seen.
void restart(const lossy::test_case& tc, bool pending, report& r)
{
    const uint16_t port = free_port();
    std::atomic<bool> deaf{ false }, silent{ false };
    std::atomic<int> restarts{ 0 };
    mdp::config acfg = restart_config(0);
    acfg.on_peer_restarted = [&](mdp::peer_id, const mdp::endpoint&) { restarts++; };
    mdp::context a(acfg);
    a.start();
    oracle::reliable_channel o;
    outcomes out(a, o);
    std::atomic<size_t> accepted{ 0 };
    const std::atomic<bool> halt{ false };
    const uint64_t n = static_cast<uint64_t>(tc.messages) / 4;
    const uint64_t m = pending ? 50 : 0;
    mdp::config first_config = restart_config(port);
    first_config.filter = [&](mdp::filter_direction dir, const mdp::endpoint&, std::span<const std::byte> datagram) {
        mdp::filter_verdict v;
        const bool data = !datagram.empty() && (static_cast<uint8_t>(datagram[0]) & 0x80) == 0;
        v.drop = dir == mdp::filter_direction::rx ? deaf.load() && data : silent.load();
        return v;
    };
    mdp::peer_id pb = 0;
    std::set<uint64_t> unconfirmed;
    {
        mdp::context b1(first_config);
        b1.start();
        consumer got(b1, o, tc, 1);
        pb = a.connect(b1.local_endpoint());
        send_tags(a, pb, o, tc, 1, n, 1, accepted, halt);
        r.need(wait_progress([&] { return out.confirmed() >= n && got.count() >= n; },
                             [&] { return out.confirmed() + got.count(); }),
               "the first run did not take its messages");
        if (pending) {
            deaf = true;
            unconfirmed = send_tags(a, pb, o, tc, n + 1, n + m, 1, accepted, halt);
            r.need(wait_progress(
                       [&] {
                           const auto s =
                               a.message_states(pb, std::vector<mdp::msg_id>(unconfirmed.begin(), unconfirmed.end()));
                           return std::ranges::all_of(s, [](mdp::message_status x) { return x == mdp::message_status::sent; });
                       },
                       [&] { return a.stats_snapshot().counters.tx_packets; }),
                   "the messages of the deaf run were not sent");
            silent = true; // not even the notice that it closes
        }
        r.keep("first_delivered", got.count());
        r.keep("first_digest", got.digest());
        if (pending) {
            b1.stop();
        } else {
            r.need(b1.stop(5s), "the first run's stop did not complete");
        }
    }
    std::this_thread::sleep_for(5ms); // a later start has a greater incarnation
    mdp::context b2(restart_config(port));
    b2.start();
    consumer got(b2, o, tc, 1);
    (void)b2.connect(a.local_endpoint());
    r.need(wait_progress([&] { return restarts.load() == 1; }, [&] { return a.stats_snapshot().counters.rx_packets; }),
           "the restart was not seen");
    send_tags(a, pb, o, tc, n + m + 1, n + m + n, 1, accepted, halt);
    r.need(wait_progress([&] { return got.count_above(n + m) >= n && out.ended() >= n + m + n; },
                         [&] { return got.count() + out.ended(); }),
           std::format("the second run did not take its messages: {} received, {} outcomes", got.count(), out.ended()));
    std::this_thread::sleep_for(100ms);
    r.need(a.stop(5s) && b2.stop(5s), "a stop did not complete");
    got.finish();
    out.finish();
    // the messages of the deaf run have an unknown outcome and were delivered nowhere
    for (const uint64_t id : out.of(mdp::event_type::peer_restarted)) {
        o.timed_out(0, id);
    }
    r.oracle(o, true);
    r.need(got.damaged() == 0 && out.twice() == 0, "a damaged payload or an event twice");
    r.need(out.of(mdp::event_type::peer_restarted) == unconfirmed, "what ended as restarted is not what was pending");
    r.keep("accepted", accepted.load());
    r.keep("restarts_reported", restarts.load());
    const std::set<uint64_t> second = got.tags();
    r.need(second.empty() || *second.begin() > n, "a message of the first run reached the second");
    r.keep("second_run_received_new", got.count_above(n + m));
    r.keep("second_new_digest", got.digest(n + m));
    r.note("second_run_received_pending", got.count() - got.count_above(n + m));
    out.keep(r);
}

// One side stops while the sender sends. Which messages make it depends on the moment, so the conditions are compared:
// what the sender saw confirmed is what the application got, what was refused it did not get, every accepted message has
// an outcome and both stops complete.
void stop_under_load(const lossy::test_case& tc, bool receiver_stops, report& r)
{
    mdp::loss_filter fa(faults_of(tc, tc.seed * 2)), fb(faults_of(tc, tc.seed * 2 + 1));
    mdp::context a(node(tc, 0, fa, 100000));
    mdp::context b(node(tc, 1, fb, 100000));
    a.start();
    b.start();
    const mdp::peer_id pb = a.connect(b.local_endpoint());
    (void)b.connect(a.local_endpoint());
    oracle::reliable_channel o;
    consumer got(b, o, tc, 1);
    outcomes out(a, o);
    std::atomic<size_t> accepted{ 0 };
    std::atomic<bool> halt{ false };
    std::set<uint64_t> ids;
    const auto n = static_cast<size_t>(tc.messages);
    std::thread sender([&] { ids = send_tags(a, pb, o, tc, 1, 100 * n, 1, accepted, halt); });
    r.need(wait_progress([&] { return got.count() >= n / 4; }, [&] { return got.count(); }), "the load did not start");
    bool stopped = false;
    if (receiver_stops) {
        stopped = b.stop(20s, 20s);
        halt = true;
    } else {
        stopped = a.stop(20s, 20s);
        halt = true;
    }
    sender.join();
    r.need(wait_progress([&] { return out.ended() >= ids.size(); }, [&] { return out.ended(); }),
           std::format("{} of {} accepted messages have an outcome", out.ended(), ids.size()));
    std::this_thread::sleep_for(100ms);
    if (receiver_stops) {
        r.need(a.stop(20s), "the sender's stop did not complete");
    } else {
        // the receiver can only end its sequence when it heard the gone sender's last watermark, which loss may take
        r.note("receiver_stop_completed", b.stop(2s));
    }
    got.finish();
    out.finish();
    const auto received = got.ids();
    const auto confirmed = out.of(mdp::event_type::delivered);
    const auto refused = out.of(mdp::event_type::refused_by_peer);
    r.need(std::ranges::includes(received, confirmed), "a message was confirmed that the application did not get");
    r.need(std::ranges::none_of(refused, [&](uint64_t id) { return received.contains(id); }),
           "a refused message was delivered");
    r.need(out.of(mdp::event_type::timeout).empty(),
           std::format("{} messages timed out", out.of(mdp::event_type::timeout).size()));
    r.oracle(o, false);
    r.need(got.damaged() == 0 && out.twice() == 0, "a damaged payload or an event twice");
    r.keep("stop_completed", stopped);
    r.keep("received_equals_confirmed", received == confirmed);
    r.note("accepted", ids.size());
    r.note("received", got.count());
    r.note("refused", refused.size());
}

struct scenario
{
    std::string name;
    std::function<void(int messages, report&)> run;
};

lossy::test_case faults(double loss, double dup, double reorder, uint64_t seed, int messages)
{
    lossy::test_case c;
    c.loss = loss;
    c.duplicate = dup;
    c.reorder = reorder;
    c.seed = seed;
    c.messages = messages;
    c.max_size = 4096;
    return c;
}

std::vector<scenario> scenarios()
{
    std::vector<scenario> s;
    const auto add = [&](const std::string& name,
                         double loss,
                         double dup,
                         double reorder,
                         uint64_t seed,
                         const std::function<void(lossy::test_case&)>& more = {}) {
        s.push_back({ name, [=](int messages, report& r) {
                         lossy::test_case c = faults(loss, dup, reorder, seed, messages);
                         if (more) {
                             more(c);
                         }
                         transfer(c, r);
                     } });
    };
    add("clean", 0, 0, 0, 1);
    add("loss-10%", 0.10, 0, 0, 2);
    add("dup-20%", 0, 0.20, 0, 3);
    add("reorder-30%", 0, 0, 0.30, 4);
    add("loss-dup-reorder", 0.10, 0.10, 0.20, 5);
    add("large-loss-5%", 0.05, 0, 0, 6, [](lossy::test_case& c) {
        c.messages /= 10;
        c.max_size = 256 * 1024;
    });
    add("slow-application", 0.05, 0, 0, 7, [](lossy::test_case& c) {
        c.messages /= 4;
        c.rx_queue = 64;
        c.consumer_delay_us = 100;
    });
    add("threads", 0.10, 0.10, 0, 8, [](lossy::test_case& c) {
        c.sender_threads = 4;
        c.consumer_threads = 3;
    });
    s.push_back({ "restart-idle", [](int messages, report& r) { restart(faults(0, 0, 0, 9, messages), false, r); } });
    s.push_back({ "restart-pending", [](int messages, report& r) { restart(faults(0, 0, 0, 10, messages), true, r); } });
    s.push_back(
        { "stop-sender", [](int messages, report& r) { stop_under_load(faults(0.05, 0.05, 0.05, 11, messages), false, r); } });
    s.push_back(
        { "stop-receiver", [](int messages, report& r) { stop_under_load(faults(0.05, 0.05, 0.05, 12, messages), true, r); } });
    return s;
}

} // namespace

int main(int argc, char** argv)
{
    int messages = 4000;
    std::set<std::string> wanted;
    const auto all = scenarios();
    for (int i = 1; i < argc; i++) {
        const std::string a = argv[i];
        if (a == "--list") {
            for (const auto& s : all) {
                std::printf("%s\n", s.name.c_str());
            }
            return 0;
        }
        if (a == "--messages" && i + 1 < argc) {
            messages = std::atoi(argv[++i]);
        } else if (std::ranges::any_of(all, [&](const scenario& s) { return s.name == a; })) {
            wanted.insert(a);
        } else {
            std::fprintf(stderr, "usage: %s [--list] [--messages N] [SCENARIO...]\n", argv[0]);
            return 2;
        }
    }
    if (messages < 100) {
        std::fprintf(stderr, "invariance_driver: --messages is at least 100\n");
        return 2;
    }
    bool held = true;
    for (const auto& s : all) {
        if (!wanted.empty() && !wanted.contains(s.name)) {
            continue;
        }
        std::printf("begin %s\n", s.name.c_str());
        std::fflush(stdout);
        report r;
        try {
            s.run(messages, r);
        } catch (const std::exception& e) {
            r.problems.push_back(std::string("exception: ") + e.what());
        }
        for (const auto& x : r.same) {
            std::printf("same %s\n", x.c_str());
        }
        for (const auto& x : r.info) {
            std::printf("info %s\n", x.c_str());
        }
        for (const auto& x : r.problems) {
            std::printf("problem %s\n", x.c_str());
        }
        std::printf("end %s %s\n", s.name.c_str(), r.problems.empty() ? "ok" : "failed");
        std::fflush(stdout);
        held &= r.problems.empty();
    }
    return held ? 0 : 1;
}
