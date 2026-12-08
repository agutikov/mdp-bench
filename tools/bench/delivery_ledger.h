#pragma once

// delivery_ledger: which of the message ids 1 .. capacity-1 have arrived. A program that claims to deliver every message
// exactly once records each arrival here and asks at the end: complete(sent) holds only when every id of 1 .. sent arrived
// once, none twice and none outside that range. Used by the programs of tools/raw_mdp and tools/mdp_calls. One thread
// records; the counters may be read by another.

#include <algorithm>
#include <atomic>
#include <bit>
#include <cstddef>
#include <cstdint>
#include <vector>

namespace raw {

class delivery_ledger
{
public:
    // Room for the ids 1 .. capacity - 1; the memory is touched here, not while recording.
    explicit delivery_ledger(uint64_t capacity) : words_((capacity + 63) / 64, 0), capacity_(capacity) {}

    // One arrival of `id`. False when it is not a first arrival of an id in range.
    bool record(uint64_t id)
    {
        if (id == 0 || id >= capacity_) {
            add(foreign_);
            return false;
        }
        uint64_t& word = words_[id / 64];
        const uint64_t bit = uint64_t{ 1 } << (id % 64);
        if ((word & bit) != 0) {
            add(repeated_);
            return false;
        }
        word |= bit;
        highest_ = std::max(highest_, id);
        add(first_);
        return true;
    }

    [[nodiscard]] uint64_t first_arrivals() const { return first_.load(std::memory_order_relaxed); }
    [[nodiscard]] uint64_t repeated() const { return repeated_.load(std::memory_order_relaxed); }
    [[nodiscard]] uint64_t foreign() const { return foreign_.load(std::memory_order_relaxed); }

    // The ids of 1 .. sent that never arrived. Call when nothing records any more.
    [[nodiscard]] uint64_t missing(uint64_t sent) const
    {
        uint64_t seen = 0;
        const uint64_t last = std::min(sent, capacity_ - 1);
        for (uint64_t i = 0; i <= last / 64 && i < words_.size(); i++) {
            uint64_t word = words_[i];
            if (i == last / 64 && last % 64 != 63) {
                word &= (uint64_t{ 1 } << (last % 64 + 1)) - 1;
            }
            seen += static_cast<uint64_t>(std::popcount(word));
        }
        return sent - seen;
    }

    // Every id of 1 .. sent arrived exactly once and nothing else arrived. Call when nothing records any more.
    [[nodiscard]] bool complete(uint64_t sent) const
    {
        return sent < capacity_ && repeated() == 0 && foreign() == 0 && highest_ <= sent && missing(sent) == 0;
    }

private:
    static void add(std::atomic<uint64_t>& a) { a.store(a.load(std::memory_order_relaxed) + 1, std::memory_order_relaxed); }

    std::vector<uint64_t> words_;
    uint64_t capacity_;
    uint64_t highest_ = 0;
    std::atomic<uint64_t> first_{ 0 }, repeated_{ 0 }, foreign_{ 0 };
};

} // namespace raw
