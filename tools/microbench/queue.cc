// The queue of retransmission deadlines: every datagram sent sets the deadline of its message, a confirmation cancels it,
// and the messages whose deadline passed come out in its order. Operations: every data datagram sent and every
// confirmation entry that ends a message. Time is the number of the operation, the timeout a constant of it.
#include "harness.h"
#include "id_table.h"

#include <deque>
#include <map>
#include <set>
#include <utility>
#include <vector>

namespace {

using microbench::digest;
using microbench::record;
using microbench::trace;

constexpr uint64_t timeout = 64;

// A queue gives: arm(id, due), cancel(id), expire(now, digest).
template<class Queue>
uint64_t replay(const trace& t, digest& d)
{
    std::vector<Queue> peers(t.peers + 1);
    uint64_t now = 0;
    for (const record& r : t.records) {
        if (r.kind == 'r' || (r.kind == 'c' && r.entry == microbench::entry_blocks)) {
            continue;
        }
        Queue& q = peers[r.peer];
        now++;
        q.expire(now, d);
        if (r.kind == 's') {
            q.arm(r.id, now + timeout);
        } else {
            d.add(q.cancel(r.id) ? 1 : 0);
        }
    }
    return now;
}

struct ordered
{
    std::map<uint64_t, uint64_t> due; // id -> due
    std::set<std::pair<uint64_t, uint64_t>> order;
    void arm(uint64_t id, uint64_t at)
    {
        const auto [it, fresh] = due.try_emplace(id, at);
        if (!fresh) {
            order.erase({ it->second, id });
            it->second = at;
        }
        order.insert({ at, id });
    }
    bool cancel(uint64_t id)
    {
        const auto it = due.find(id);
        if (it == due.end()) {
            return false;
        }
        order.erase({ it->second, id });
        due.erase(it);
        return true;
    }
    void expire(uint64_t now, digest& d)
    {
        while (!order.empty() && order.begin()->first <= now) {
            const uint64_t id = order.begin()->second;
            d.add(id);
            order.erase(order.begin());
            due.erase(id);
        }
    }
};

// With one timeout, deadlines are set in the order they fall due: a first-in first-out list, entries overtaken by a later
// arm or a cancel dropped when they reach its front.
struct fifo
{
    peer::id_table<uint64_t> due;
    std::deque<std::pair<uint64_t, uint64_t>> order; // (due, id)
    void arm(uint64_t id, uint64_t at)
    {
        due.take(id);
        due.insert(id, at);
        order.emplace_back(at, id);
    }
    bool cancel(uint64_t id) { return due.take(id).has_value(); }
    void expire(uint64_t now, digest& d)
    {
        while (!order.empty() && order.front().first <= now) {
            const auto [at, id] = order.front();
            order.pop_front();
            if (const auto current = due.take(id)) {
                if (*current == at) {
                    d.add(id);
                } else {
                    due.insert(id, *current);
                }
            }
        }
    }
};

} // namespace

int main(int argc, char** argv)
{
    static constexpr microbench::candidate candidates[] = {
        { "node_set", "std::set of (due, id) beside a std::map of ids: two nodes per message", replay<ordered> },
        { "fifo",
          "a std::deque in the order of arming, overtaken entries dropped at its front; deadlines in a table of slots",
          replay<fifo> },
    };
    return microbench::run(argc, argv, "queue", candidates, stdout);
}
