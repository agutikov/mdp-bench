#include "batch_load.h"

#include "mdp/config.h"

#include <algorithm>
#include <cstdint>

namespace peer {

namespace {

constexpr uint64_t word_bits = 64;

} // namespace

sequence_window::sequence_window() : words_(span / word_bits) {}

bool sequence_window::bit(uint64_t number) const
{
    const uint64_t at = number % span;
    return (words_[at / word_bits] >> (at % word_bits) & 1U) != 0;
}

void sequence_window::set(uint64_t number)
{
    const uint64_t at = number % span;
    words_[at / word_bits] |= uint64_t{ 1 } << (at % word_bits);
}

void sequence_window::clear(uint64_t number)
{
    const uint64_t at = number % span;
    words_[at / word_bits] &= ~(uint64_t{ 1 } << (at % word_bits));
}

bool sequence_window::take(uint64_t number)
{
    if (number < low_) {
        return false;
    }
    if (number == low_ && !bit(number + 1)) {
        low_++; // in order and nothing waiting above: no bit is touched
        return true;
    }
    if (number >= low_ + span) {
        const uint64_t low = number - span + 1;
        if (low - low_ >= span) {
            std::ranges::fill(words_, uint64_t{ 0 });
        } else {
            for (uint64_t n = low_; n < low; n++) {
                clear(n);
            }
        }
        low_ = low;
    }
    if (bit(number)) {
        return false;
    }
    set(number);
    while (bit(low_)) {
        clear(low_);
        low_++;
    }
    return true;
}

number_check::source_state& number_check::of(mdp::peer_id peer)
{
    if (last_ == nullptr || peer != last_peer_) {
        last_ = &sources_[peer]; // a map: the address of a source stays
        last_peer_ = peer;
    }
    return *last_;
}

bool number_check::take(mdp::peer_id source, uint64_t number)
{
    auto& s = of(source);
    if (number == 0 || !s.seen.take(number)) {
        duplicates_++;
        return false;
    }
    s.received++;
    s.highest = std::max(s.highest, number);
    return true;
}

bool number_check::end(mdp::peer_id source, uint64_t count)
{
    auto& s = of(source);
    if (s.ended) {
        return false;
    }
    s.ended = true;
    s.announced = count;
    return true;
}

uint64_t number_check::missing() const
{
    uint64_t n = 0;
    for (const auto& [peer, s] : sources_) {
        const uint64_t expected = s.ended ? s.announced : s.highest;
        n += expected > s.received ? expected - s.received : 0;
    }
    return n;
}

} // namespace peer
