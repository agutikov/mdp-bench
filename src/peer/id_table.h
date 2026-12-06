// A table from a number that counts up (message ids of one peer, request numbers to one destination) to a value: slots
// indexed by the low bits of the number, no allocation per entry.
#pragma once

#include <cstddef>
#include <cstdint>
#include <optional>
#include <unordered_map>
#include <utility>
#include <vector>

namespace peer {

// The entry of number `id` is in slot `id & (capacity() - 1)`, or, when that slot is taken by another number, in an
// overflow map: of two numbers that meet in a slot the older one goes there, once less than half of the slots are in
// use; with more in use the capacity is doubled instead. So the capacity follows the number of entries (it is never
// more than four times their largest number, or the initial one), never the span of the numbers: one entry that stays
// for long while the numbers move on costs one overflow entry. Not thread-safe. 0 marks a free slot, so an entry of
// number 0 is kept in the overflow map.
template<class T>
class id_table
{
public:
    static constexpr size_t initial_slots = 64;

    // `slots` is a power of two.
    explicit id_table(size_t slots = initial_slots) : slots_(slots) {}

    // False, and nothing changes, when `id` already has an entry.
    bool insert(uint64_t id, T value)
    {
        if (id == 0 || (!overflow_.empty() && overflow_.contains(id))) {
            return overflow_.try_emplace(id, std::move(value)).second;
        }
        for (;;) {
            slot& s = at(id);
            if (s.id == 0) {
                s.id = id;
                s.value = std::move(value);
                in_slots_++;
                return true;
            }
            if (s.id == id) {
                return false;
            }
            if (in_slots_ * 2 < slots_.size()) {
                if (s.id < id) {
                    overflow_.try_emplace(s.id, std::move(s.value));
                    s.id = id;
                    s.value = std::move(value);
                } else {
                    overflow_.try_emplace(id, std::move(value));
                }
                return true;
            }
            grow();
        }
    }

    // The entry of `id`, which is removed; nothing when there is none.
    std::optional<T> take(uint64_t id)
    {
        if (id != 0) {
            slot& s = at(id);
            if (s.id == id) {
                s.id = 0;
                in_slots_--;
                return std::move(s.value);
            }
        }
        if (overflow_.empty()) {
            return std::nullopt;
        }
        const auto node = overflow_.extract(id);
        if (node.empty()) {
            return std::nullopt;
        }
        return std::optional<T>{ std::move(node.mapped()) };
    }

    [[nodiscard]] size_t size() const { return in_slots_ + overflow_.size(); }
    [[nodiscard]] size_t capacity() const { return slots_.size(); }
    [[nodiscard]] size_t overflow_size() const { return overflow_.size(); }

private:
    struct slot
    {
        uint64_t id = 0; // 0: free
        T value{};
    };

    slot& at(uint64_t id) { return slots_[id & (slots_.size() - 1)]; }

    // Numbers that differ in the low bits of the old capacity still differ in those of the new: no two entries meet.
    void grow()
    {
        std::vector<slot> old(slots_.size() * 2);
        old.swap(slots_);
        for (slot& s : old) {
            if (s.id != 0) {
                at(s.id) = std::move(s);
            }
        }
    }

    std::vector<slot> slots_;
    std::unordered_map<uint64_t, T> overflow_;
    size_t in_slots_ = 0;
};

} // namespace peer
