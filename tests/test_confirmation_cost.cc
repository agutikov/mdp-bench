// What one confirmation entry of the library costs in memory. The bounded-memory verdict of mdp_peer
// (src/peer/verdicts.h) explains the memory of the entries a receiver keeps by the gauge `pending_confirmations` at
// `confirmation_entry_bytes` each; this holds that number to the structure of the receiver window: an entry
// (a message received) is one record of 40 bytes in a ring that doubles from 64 records (no allocation per entry), so that
// a window of n ids holds at most the ring that has room for them (under twice 40 bytes each) and, while it doubles, the ring
// before it (three halves of that), and the number the verdict uses is not below that.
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
    // 64 records, doubled until the ring has room for the ids: 64 * 2^k records, once each
    const uint64_t held = w.record_bytes(); // the last ring, which is all the window holds when it is done
    CHECK_EQ(held, 32768 * sizeof(uint64_t) * 5);
    CHECK_EQ(calls, 10u);
    CHECK_EQ(bytes, (2 * held) - (64 * sizeof(uint64_t) * 5)); // every ring that was allocated: 64, 128, ... 32768 records
    // the most the window holds at one moment: the ring and, while it doubles, the one it replaces
    const uint64_t most = held + (held / 2);
    std::printf("a received entry: %llu bytes of ring, %llu with the ring that it replaces, against the %llu of the verdict\n",
                static_cast<unsigned long long>(held / n),
                static_cast<unsigned long long>(most / n),
                static_cast<unsigned long long>(peer::confirmation_entry_bytes));
    CHECK(most <= n * peer::confirmation_entry_bytes);
    return CHECK_RESULT();
}
