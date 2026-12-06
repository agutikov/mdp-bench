// The receiver window as a whole: ids accepted and confirmed, due entries sent and sent again until the sender's
// watermark passes them. Operations: every data datagram received (classify, then accept or rearm), every poll for the
// entries due (one a batch of 32 datagrams), every watermark. Time is the number of the datagram in milliseconds; the
// base of the back-off is 64 of them. The watermark is what the sender has learned from the confirmations: the ids
// received without a hole, 16 ticks late, and for three batches of ten 192 late (those messages are confirmed again).
//
// `node_set` is a std::map of the ids and a std::set of (due, id): two nodes a message (the reference); `library` is the
// library's window as the library has it.
#include "harness.h"

#include "receiver_window.h"
#include "wire.h"

#include <deque>
#include <map>
#include <memory>
#include <mutex>
#include <set>
#include <vector>

namespace {

using microbench::digest;
using microbench::record;
using microbench::trace;
using ms = std::chrono::milliseconds;

constexpr uint64_t batch = 32;
constexpr uint64_t poll_words = 1024;
constexpr int64_t base_delay = 64;
constexpr int64_t lag_short = 16;
constexpr int64_t lag_long = 192;

// The node form of the window's confirmed ids and due times: the reference every other form of them is held to (the form
// the library's window had before its records were a ring and its due ids lists).
class node_set
{
public:
    using entry_out = mdp::receiver_window::entry_out;
    using verdict = mdp::receiver_window::verdict;

    explicit node_set(const mdp::receiver_window::params& p) : params_(p) {}

    [[nodiscard]] verdict classify(mdp::msg_id id) const
    {
        if (id <= pccmid_) {
            return verdict::stale;
        }
        return confirmed_.contains(id) ? verdict::duplicate : verdict::fresh;
    }
    void accept(mdp::msg_id id, mdp::time_point now)
    {
        if (confirmed_.contains(id) || id <= pccmid_) {
            return;
        }
        set_due(id, now);
    }
    void rearm(mdp::msg_id id, mdp::time_point now)
    {
        if (confirmed_.contains(id)) {
            set_due(id, now);
        }
    }
    void on_watermark(uint64_t w)
    {
        if (w <= pccmid_) {
            return;
        }
        pccmid_ = w;
        while (!confirmed_.empty() && confirmed_.begin()->first <= w) {
            const auto it = confirmed_.begin();
            by_due_.erase({ it->second.due, it->first });
            confirmed_.erase(it);
        }
    }
    std::vector<entry_out> poll(mdp::time_point now, size_t max_words)
    {
        std::vector<entry_out> out;
        std::vector<key> due;
        for (auto it = by_due_.begin(); it != by_due_.end() && it->first <= now && due.size() < max_words; ++it) {
            due.push_back(*it);
        }
        for (const key& k : due) {
            const mdp::msg_id id = k.second;
            rec& r = confirmed_[id];
            by_due_.erase(k);
            out.push_back({ .word = mdp::wire::make_entry(mdp::wire::entry_received, id), .repeat = r.sends > 0 });
            r.sends++;
            r.due = now + mdp::backoff(params_.delay, r.sends, params_.max_backoff_doublings);
            by_due_.insert({ r.due, id });
        }
        return out;
    }
    [[nodiscard]] size_t confirmed() const { return confirmed_.size(); }

private:
    struct rec
    {
        uint32_t sends = 0;
        mdp::time_point due;
    };
    using key = std::pair<mdp::time_point, mdp::msg_id>;

    void set_due(mdp::msg_id id, mdp::time_point due)
    {
        rec& r = confirmed_[id];
        by_due_.erase({ r.due, id });
        r.due = due;
        by_due_.insert({ due, id });
    }

    mdp::receiver_window::params params_;
    uint64_t pccmid_ = 0;
    std::map<mdp::msg_id, rec> confirmed_;
    std::set<key> by_due_;
};

struct event
{
    char kind; // 'r' a datagram, 'p' a poll, 'w' a watermark
    uint32_t peer;
    uint64_t id; // the id of 'r', the watermark of 'w'
    int64_t tick;
};

// The events of a trace, in the order they happen: built once for a trace (the same for every candidate).
const std::vector<event>& schedule_of(const trace& t)
{
    static std::map<const trace*, std::vector<event>> cache;
    static std::mutex m;
    std::scoped_lock l(m);
    const auto found = cache.find(&t);
    if (found != cache.end()) {
        return found->second;
    }
    struct peer_state
    {
        uint64_t floor = 0;
        bool started = false;
        std::set<uint64_t> above;
        std::deque<std::pair<int64_t, uint64_t>> history; // (tick, floor) where the floor moved
        uint64_t announced = 0;
        bool active = false;
    };
    std::vector<peer_state> peers(t.peers + 1);
    std::vector<event> out;
    int64_t tick = 0;
    uint64_t received = 0;
    for (const record& r : t.records) {
        if (r.kind != 'r') {
            continue;
        }
        tick++;
        peer_state& s = peers[r.peer];
        if (!s.started) {
            s.started = true;
            s.floor = r.id - 1;
            s.announced = s.floor;
            out.push_back({ 'w', r.peer, s.floor, tick });
        }
        out.push_back({ 'r', r.peer, r.id, tick });
        s.active = true;
        if (r.id > s.floor) {
            s.above.insert(r.id);
            const uint64_t before = s.floor;
            while (!s.above.empty() && *s.above.begin() == s.floor + 1) {
                s.above.erase(s.above.begin());
                s.floor++;
            }
            if (s.floor != before) {
                s.history.emplace_back(tick, s.floor);
            }
        }
        if (++received % batch == 0) {
            const int64_t lag = (received / batch) % 10 < 3 ? lag_long : lag_short;
            for (uint32_t p = 1; p <= t.peers; p++) {
                peer_state& q = peers[p];
                uint64_t w = q.announced;
                while (!q.history.empty() && q.history.front().first <= tick - lag) {
                    w = q.history.front().second;
                    q.history.pop_front();
                }
                if (q.active) {
                    out.push_back({ 'p', p, 0, tick });
                    q.active = false;
                }
                if (w > q.announced) {
                    q.announced = w;
                    out.push_back({ 'w', p, w, tick });
                }
            }
        }
    }
    return cache.emplace(&t, std::move(out)).first->second;
}

mdp::time_point at(int64_t tick)
{
    return mdp::time_point{} + ms(tick);
}

mdp::receiver_window::params window_params()
{
    mdp::receiver_window::params p;
    p.delay = ms(base_delay);
    return p;
}

template<class Window>
uint64_t replay(const trace& t, digest& d)
{
    std::vector<std::unique_ptr<Window>> peers(t.peers + 1);
    for (auto& w : peers) {
        w = std::make_unique<Window>(window_params());
    }
    uint64_t operations = 0;
    for (const event& e : schedule_of(t)) {
        Window& w = *peers[e.peer];
        if (e.kind == 'r') {
            const auto v = w.classify(e.id);
            d.add(static_cast<uint64_t>(v));
            if (v == mdp::receiver_window::verdict::fresh) {
                w.accept(e.id, at(e.tick));
            } else if (v == mdp::receiver_window::verdict::duplicate) {
                w.rearm(e.id, at(e.tick));
            }
        } else if (e.kind == 'p') {
            const auto entries = w.poll(at(e.tick), poll_words);
            d.add(entries.size());
            for (const auto& x : entries) {
                d.add(x.word * 2 + (x.repeat ? 1 : 0));
            }
        } else {
            w.on_watermark(e.id);
            d.add(w.confirmed());
        }
        operations++;
    }
    return operations;
}

} // namespace

int main(int argc, char** argv)
{
    static constexpr microbench::candidate candidates[] = {
        { "node_set", "a std::map of the ids and a std::set of (due, id): two nodes per message", replay<node_set> },
        { "ring_lists",
          "the library's window: a record per id in a ring, the due ids in lists linked through the records",
          replay<mdp::receiver_window> },
    };
    return microbench::run(argc, argv, "window", candidates, stdout);
}
