// Which ids, and which blocks of them, were received: the receiver's side. Operations: every data datagram received,
// which is new, a duplicate or below the floor. The floor stands for the watermark of the sender: every 32 datagrams of a
// peer it advances over the messages that are complete.
#include "harness.h"

#include <bit>
#include <deque>
#include <map>
#include <set>
#include <vector>

namespace {

using microbench::digest;
using microbench::record;
using microbench::trace;

enum verdict : uint8_t
{
    stale,
    duplicate,
    fresh,
    completed,
};

constexpr uint64_t advance_every = 32;

struct blocks
{
    std::vector<uint64_t> bits;
    uint64_t have = 0;
    // True when the block was not there.
    bool set(uint64_t b, uint64_t count)
    {
        if (bits.empty()) {
            bits.assign((count + 63) / 64, 0);
        }
        const uint64_t mask = 1ULL << (b % 64);
        if ((bits[b / 64] & mask) != 0) {
            return false;
        }
        bits[b / 64] |= mask;
        have++;
        return true;
    }
};

// A window gives: floor, take(id, block, count of blocks) -> verdict, advance().
template<class Window>
uint64_t replay(const trace& t, digest& d)
{
    std::vector<Window> peers(t.peers + 1);
    std::vector<uint64_t> seen(t.peers + 1, 0);
    uint64_t operations = 0;
    for (const record& r : t.records) {
        if (r.kind != 'r') {
            continue;
        }
        Window& w = peers[r.peer];
        if (seen[r.peer] == 0) {
            w.floor = r.id - 1;
        }
        d.add(r.id <= w.floor ? stale : w.take(r.id, r.block, t.blocks(r.size)));
        if (++seen[r.peer] % advance_every == 0) {
            w.advance();
            d.add(w.floor);
        }
        operations++;
    }
    return operations;
}

struct nodes
{
    uint64_t floor = 0;
    std::set<uint64_t> done;
    std::map<uint64_t, blocks> partial;
    verdict take(uint64_t id, uint64_t block, uint64_t count)
    {
        if (done.contains(id)) {
            return duplicate;
        }
        if (count > 1) {
            blocks& b = partial[id];
            if (!b.set(block, count)) {
                return duplicate;
            }
            if (b.have < count) {
                return fresh;
            }
            partial.erase(id);
        }
        done.insert(id);
        return completed;
    }
    void advance()
    {
        while (!done.empty() && *done.begin() == floor + 1) {
            done.erase(done.begin());
            floor++;
        }
    }
};

struct window
{
    struct state
    {
        bool done = false;
        blocks partial;
    };
    uint64_t floor = 0;
    std::deque<state> ids; // ids[i] is id floor + 1 + i
    verdict take(uint64_t id, uint64_t block, uint64_t count)
    {
        const uint64_t at = id - floor - 1;
        if (at >= ids.size()) {
            ids.resize(at + 1);
        }
        state& s = ids[at];
        if (s.done) {
            return duplicate;
        }
        if (count > 1) {
            if (!s.partial.set(block, count)) {
                return duplicate;
            }
            if (s.partial.have < count) {
                return fresh;
            }
            s.partial = {};
        }
        s.done = true;
        return completed;
    }
    void advance()
    {
        while (!ids.empty() && ids.front().done) {
            ids.pop_front();
            floor++;
        }
    }
};

} // namespace

int main(int argc, char** argv)
{
    static constexpr microbench::candidate candidates[] = {
        { "node_set", "std::set of complete ids above the floor, std::map of partial ones: a node per message", replay<nodes> },
        { "id_window", "a std::deque of states indexed by id minus floor", replay<window> },
    };
    return microbench::run(argc, argv, "confirm", candidates, stdout);
}
