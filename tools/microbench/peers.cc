// Address to peer: every datagram, sent or received, finds the record of the peer by its address. Operations: every data
// datagram of the trace.
#include "harness.h"

#include "mdp/config.h"

#include <algorithm>
#include <functional>
#include <map>
#include <unordered_map>
#include <utility>
#include <vector>

namespace {

using microbench::digest;
using microbench::record;
using microbench::trace;

// The address a peer number stands for: hosts of one network, ports apart.
mdp::endpoint address(uint32_t peer)
{
    return { asio::ip::address_v4(0x0a000000U + peer * 7U), static_cast<uint16_t>(40000U + peer % 1000U) };
}

template<class Table>
uint64_t replay(const trace& t, digest& d)
{
    std::vector<mdp::endpoint> addresses(t.peers + 1);
    for (uint32_t p = 1; p <= t.peers; p++) {
        addresses[p] = address(p);
    }
    Table table;
    uint32_t made = 0;
    uint64_t operations = 0;
    for (const record& r : t.records) {
        if (r.kind == 'c') {
            continue;
        }
        d.add(table.get(addresses[r.peer], made));
        operations++;
    }
    return operations;
}

struct tree
{
    std::map<mdp::endpoint, uint32_t> m;
    uint32_t get(const mdp::endpoint& a, uint32_t& made)
    {
        const auto [it, fresh] = m.try_emplace(a, 0);
        if (fresh) {
            it->second = ++made;
        }
        return it->second;
    }
};

struct endpoint_hash
{
    size_t operator()(const mdp::endpoint& a) const
    {
        const uint64_t v4 = a.address().is_v4() ? a.address().to_v4().to_uint() : 0;
        return std::hash<uint64_t>{}((v4 << 16U) | a.port());
    }
};

struct hashed
{
    std::unordered_map<mdp::endpoint, uint32_t, endpoint_hash> m;
    uint32_t get(const mdp::endpoint& a, uint32_t& made)
    {
        const auto [it, fresh] = m.try_emplace(a, 0);
        if (fresh) {
            it->second = ++made;
        }
        return it->second;
    }
};

struct sorted
{
    std::vector<std::pair<mdp::endpoint, uint32_t>> v;
    uint32_t get(const mdp::endpoint& a, uint32_t& made)
    {
        auto it = std::ranges::lower_bound(v, a, std::less<>{}, &std::pair<mdp::endpoint, uint32_t>::first);
        if (it == v.end() || it->first != a) {
            it = v.insert(it, { a, ++made });
        }
        return it->second;
    }
};

} // namespace

int main(int argc, char** argv)
{
    static constexpr microbench::candidate candidates[] = {
        { "tree_map", "std::map by address, as the peer table has it", replay<tree> },
        { "hash_map", "std::unordered_map with a hash of address and port", replay<hashed> },
        { "sorted_vector", "a sorted std::vector searched by halves", replay<sorted> },
    };
    return microbench::run(argc, argv, "peers", candidates, stdout);
}
