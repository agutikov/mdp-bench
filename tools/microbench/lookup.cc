// Message id to record, the sender's side: a record per message from its first datagram to the confirmation that it
// arrived. Operations: every data datagram sent (insert, or find for a retransmission) and every confirmation entry.
#include "harness.h"
#include "id_table.h"

#include <map>
#include <optional>
#include <unordered_map>
#include <vector>

namespace {

using microbench::digest;
using microbench::record;
using microbench::trace;

struct entry
{
    uint64_t size = 0;
    uint64_t datagrams = 0;
};

constexpr uint64_t unknown = ~0ULL;

// A table gives: sent(id, size) -> datagrams of the message so far; ask(id) -> datagrams or unknown; end(id) -> a value
// of the record that is removed, or unknown.
template<class Table>
uint64_t replay(const trace& t, digest& d)
{
    std::vector<Table> peers(t.peers + 1);
    uint64_t operations = 0;
    for (const record& r : t.records) {
        if (r.kind == 'r') {
            continue;
        }
        Table& table = peers[r.peer];
        if (r.kind == 's') {
            d.add(table.sent(r.id, r.size));
        } else if (r.entry == microbench::entry_blocks) {
            d.add(table.ask(r.id));
        } else {
            d.add(table.end(r.id));
        }
        operations++;
    }
    return operations;
}

template<class Map>
struct associative
{
    Map m;
    uint64_t sent(uint64_t id, uint64_t size)
    {
        const auto [it, fresh] = m.try_emplace(id, entry{ .size = size });
        return ++it->second.datagrams;
    }
    uint64_t ask(uint64_t id) const
    {
        const auto it = m.find(id);
        return it == m.end() ? unknown : it->second.datagrams;
    }
    uint64_t end(uint64_t id)
    {
        const auto it = m.find(id);
        if (it == m.end()) {
            return unknown;
        }
        const uint64_t v = it->second.size * 1000 + it->second.datagrams;
        m.erase(it);
        return v;
    }
};

struct slots
{
    peer::id_table<entry> table;
    uint64_t sent(uint64_t id, uint64_t size)
    {
        entry e = table.take(id).value_or(entry{ .size = size });
        e.datagrams++;
        table.insert(id, e);
        return e.datagrams;
    }
    uint64_t ask(uint64_t id)
    {
        const std::optional<entry> e = table.take(id);
        if (!e) {
            return unknown;
        }
        table.insert(id, *e);
        return e->datagrams;
    }
    uint64_t end(uint64_t id)
    {
        const std::optional<entry> e = table.take(id);
        return e ? e->size * 1000 + e->datagrams : unknown;
    }
};

} // namespace

int main(int argc, char** argv)
{
    static constexpr microbench::candidate candidates[] = {
        { "node_map",
          "std::map per peer: a node per message, found by comparisons",
          replay<associative<std::map<uint64_t, entry>>> },
        { "hash_map",
          "std::unordered_map per peer: a node per message, found by its hash",
          replay<associative<std::unordered_map<uint64_t, entry>>> },
        { "id_slots",
          "a table of slots indexed by the low bits of the id (src/peer/id_table.h); a lookup that keeps the record takes and "
          "puts back",
          replay<slots> },
    };
    return microbench::run(argc, argv, "lookup", candidates, stdout);
}
