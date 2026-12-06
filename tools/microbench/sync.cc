// The counters and the clock reads of a datagram. Operations: every data datagram, sent or received. The answer is the
// counters at the end: both ways must count the same. One thread: what a contended counter costs is not here.
#include "harness.h"

#include <array>
#include <atomic>
#include <chrono>
#include <cstdint>

namespace {

using microbench::digest;
using microbench::record;
using microbench::trace;

constexpr size_t counters = 10;
constexpr uint64_t batch = 32;

using values = std::array<uint64_t, counters>;

// What one datagram adds to each counter.
values counts(const trace& t, const record& r)
{
    const uint64_t n = t.payload(r.size, r.block);
    const bool tx = r.kind == 's';
    const bool multi = t.blocks(r.size) > 1;
    return { 1,
             n + 20,
             tx ? 1U : 0U,
             tx ? n : 0U,
             tx ? 0U : 1U,
             tx ? 0U : n,
             multi ? 1U : 0U,
             multi ? n : 0U,
             r.block == 0 ? 1U : 0U,
             r.block == 0 ? r.size : 0U };
}

std::atomic<int64_t> last_seen{ 0 }; // keeps the clock reads

void read_clock()
{
    last_seen.store(std::chrono::steady_clock::now().time_since_epoch().count(), std::memory_order_relaxed);
}

template<bool PerBatch>
uint64_t replay(const trace& t, digest& d)
{
    std::array<std::atomic<uint64_t>, counters> live{};
    values local{};
    uint64_t operations = 0;
    const auto flush = [&] {
        for (size_t i = 0; i < counters; i++) {
            live[i].fetch_add(local[i], std::memory_order_relaxed);
        }
        local = {};
    };
    for (const record& r : t.records) {
        if (r.kind == 'c') {
            continue;
        }
        const values v = counts(t, r);
        if constexpr (PerBatch) {
            if (operations % batch == 0) {
                read_clock();
            }
            for (size_t i = 0; i < counters; i++) {
                local[i] += v[i];
            }
            if (operations % batch == batch - 1) {
                flush();
            }
        } else {
            read_clock();
            for (size_t i = 0; i < counters; i++) {
                live[i].fetch_add(v[i], std::memory_order_relaxed);
            }
        }
        operations++;
    }
    flush();
    for (const auto& c : live) {
        d.add(c.load(std::memory_order_relaxed));
    }
    return operations;
}

} // namespace

int main(int argc, char** argv)
{
    static constexpr microbench::candidate candidates[] = {
        { "per_datagram", "ten relaxed atomic additions and a clock read for every datagram", replay<false> },
        { "per_batch", "counted locally and added once per 32 datagrams, one clock read per 32", replay<true> },
    };
    return microbench::run(argc, argv, "sync", candidates, stdout);
}
