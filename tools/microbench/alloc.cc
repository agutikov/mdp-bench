// The storage of a payload: obtained when the first datagram of a message is sent, released when a confirmation says it
// arrived. Operations: allocations and releases. The contents are not copied here (see copy).
#include "harness.h"
#include "id_table.h"

#include "mdp/buffer.h"

#include <algorithm>
#include <array>
#include <bit>
#include <cstring>
#include <memory>
#include <memory_resource>
#include <optional>
#include <utility>
#include <vector>

namespace {

using microbench::digest;
using microbench::record;
using microbench::trace;

void stamp(std::byte* data, uint64_t size, uint64_t id)
{
    std::memcpy(data, &id, std::min<uint64_t>(size, sizeof(id)));
}

uint64_t read(const std::byte* data, uint64_t size)
{
    uint64_t v = 0;
    std::memcpy(&v, data, std::min<uint64_t>(size, sizeof(v)));
    return v;
}

// A store gives: holder make(size) and give_back(holder&&), data(holder), size(holder).
template<class Store>
uint64_t replay(const trace& t, digest& d)
{
    Store store;
    std::vector<peer::id_table<typename Store::holder>> peers(t.peers + 1);
    uint64_t operations = 0;
    for (const record& r : t.records) {
        if (r.kind == 'r' || (r.kind == 'c' && r.entry == microbench::entry_blocks)) {
            continue;
        }
        auto& held = peers[r.peer];
        std::optional<typename Store::holder> h = held.take(r.id);
        if (r.kind == 's') {
            if (!h) {
                h = store.make(r.size);
                stamp(Store::data(*h), r.size, r.id);
                operations++;
            }
            held.insert(r.id, std::move(*h));
        } else if (h) {
            d.add(read(Store::data(*h), Store::size(*h)));
            d.add(Store::size(*h));
            store.give_back(std::move(*h));
            operations++;
        }
    }
    // what is still held when the trace ends
    return operations;
}

struct heap
{
    using holder = std::shared_ptr<mdp::buffer>;
    static holder make(uint64_t size) { return std::make_shared<mdp::buffer>(size); }
    static void give_back(holder&&) {}
    static std::byte* data(holder& h) { return h->data(); }
    static uint64_t size(const holder& h) { return h->size(); }
};

// Free lists by size class (powers of two): a buffer is obtained once and used again.
struct classes
{
    using holder = mdp::buffer;
    std::array<std::vector<mdp::buffer>, 64> free;
    holder make(uint64_t size)
    {
        auto& list = free[static_cast<size_t>(std::bit_width(size - 1))];
        if (list.empty()) {
            mdp::buffer b(std::bit_ceil(size));
            b.resize(size);
            return b;
        }
        mdp::buffer b = std::move(list.back());
        list.pop_back();
        b.resize(size);
        return b;
    }
    void give_back(holder&& h) { free[static_cast<size_t>(std::bit_width(h.size() - 1))].push_back(std::move(h)); }
    static std::byte* data(holder& h) { return h.data(); }
    static uint64_t size(const holder& h) { return h.size(); }
};

struct pool_resource
{
    struct holder
    {
        std::byte* p = nullptr;
        uint64_t n = 0;
    };
    std::pmr::unsynchronized_pool_resource pool;
    holder make(uint64_t size) { return { static_cast<std::byte*>(pool.allocate(size, 8)), size }; }
    void give_back(holder&& h) { pool.deallocate(h.p, h.n, 8); } // what is left goes with the pool
    static std::byte* data(holder& h) { return h.p; }
    static uint64_t size(const holder& h) { return h.n; }
};

} // namespace

int main(int argc, char** argv)
{
    static constexpr microbench::candidate candidates[] = {
        { "heap_shared", "a shared mdp::buffer per message from the heap, as a payload is held now", replay<heap> },
        { "size_classes", "free lists of mdp::buffer by power-of-two size class", replay<classes> },
        { "pmr_pool", "std::pmr::unsynchronized_pool_resource", replay<pool_resource> },
    };
    return microbench::run(argc, argv, "alloc", candidates, stdout);
}
