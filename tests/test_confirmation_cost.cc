// What one confirmation entry of the library costs in memory. The bounded-memory verdict of mdp_peer
// (src/peer/verdicts.h) explains the memory of the entries a receiver keeps by the gauge `pending_confirmations` at
// `confirmation_entry_bytes` each; this holds that number to the structure of the receiver window: an entry
// (a message received) is two nodes, one in the map by id (56 bytes asked) and one in the set by due time (48), and the
// allocator rounds each request up to a multiple of 16 after 8 bytes of its own.
// This executable replaces the global operator new with a counting one, so that the numbers are exact in every build.
#include "check.h"
#include "count_new.h"

#include "receiver_window.h"
#include "verdicts.h"

#include <chrono>
#include <cstdio>

static uint64_t allocations()
{
    return g_allocations.load(std::memory_order_relaxed);
}
static uint64_t requested()
{
    return g_allocated_bytes.load(std::memory_order_relaxed);
}

int main()
{
    constexpr uint64_t n = 20000;
    const auto now = std::chrono::steady_clock::now();
    mdp::receiver_window::params p;
    mdp::receiver_window w(p);

    const uint64_t a0 = allocations(), b0 = requested();
    for (uint64_t id = 1; id <= n; id++) {
        w.accept(id, now);
    }
    const uint64_t calls = allocations() - a0, bytes = requested() - b0;
    CHECK_EQ(w.confirmed(), n);
    CHECK_EQ(calls, 2 * n);
    CHECK_EQ(bytes % (2 * n), 0u);
    const uint64_t node = bytes / calls;              // asked of the allocator, the mean of the two
    const uint64_t chunk = (node + 8 + 15) / 16 * 16; // what a glibc-style allocator hands out
    std::printf("a received entry: 2 nodes of %llu bytes on average, %llu bytes each in the allocator\n",
                static_cast<unsigned long long>(node),
                static_cast<unsigned long long>(chunk));
    CHECK_EQ(2 * chunk, peer::confirmation_entry_bytes);
    return CHECK_RESULT();
}
