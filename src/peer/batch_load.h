// What the peer keeps when its traffic goes through the batch calls of the library (mdp/batch.h): the committed messages
// that have no outcome yet, and the sequence check of a receiver that reads nothing of a message but its number.
#pragma once

#include "id_table.h"
#include "mdp/batch.h"
#include "mdp/config.h"

#include <cstddef>
#include <cstdint>
#include <map>
#include <vector>

namespace peer {

// The latency of one message in this many is measured: its send time is kept at the sender and, one way, written into it.
inline constexpr uint64_t latency_sample_every = 64;

[[nodiscard]] constexpr bool latency_sampled(uint64_t seq)
{
    return (seq - 1) % latency_sample_every == 0;
}

// A committed message until its outcome.
struct committed_message
{
    int64_t sent_ns = 0;     // 0: not one of those whose latency is measured
    int64_t intended_ns = 0; // open loop, of those measured: when it should have been sent
    uint32_t size = 0;
    bool load = false; // false: an end-of-stream marker
};

// One destination: its sender and what was committed to it and has no outcome. Used by one thread at a time.
struct batch_destination
{
    batch_destination(mdp::batch_sender s, size_t slots) : sender(std::move(s)), pending(slots) {}

    mdp::batch_sender sender;
    id_table<committed_message> pending; // by message id
};

// Which numbers (from 1) of one source's messages were seen: all below a low mark, and a bit each for a window above it.
// A number further above than the window moves the low mark up: what it passes unseen stays unseen.
class sequence_window
{
public:
    static constexpr uint64_t span = uint64_t{ 1 } << 20U;

    sequence_window();

    // Takes `number`; false when it was taken before or lies below the low mark.
    bool take(uint64_t number);

private:
    [[nodiscard]] bool bit(uint64_t number) const;
    void set(uint64_t number);
    void clear(uint64_t number);

    std::vector<uint64_t> words_;
    uint64_t low_ = 1;
};

// The check of a receiver that reads the numbers alone: every number of every source once, as many as its end marker
// announced. Used by one thread at a time.
class number_check
{
public:
    // A load message numbered `number` from `source`; false when it was received before.
    bool take(mdp::peer_id source, uint64_t number);
    // The end marker of `source`: it sent `count` messages. False when it said so before.
    bool end(mdp::peer_id source, uint64_t count);

    [[nodiscard]] uint64_t duplicates() const { return duplicates_; }
    // Numbers not received, up to what each source announced, else up to the highest seen of it.
    [[nodiscard]] uint64_t missing() const;

private:
    struct source_state
    {
        sequence_window seen;
        uint64_t received = 0;
        uint64_t highest = 0;
        uint64_t announced = 0;
        bool ended = false;
    };
    source_state& of(mdp::peer_id peer);

    std::map<mdp::peer_id, source_state> sources_;
    source_state* last_ = nullptr; // of the message taken last: the next one is its, nearly always
    mdp::peer_id last_peer_ = 0;
    uint64_t duplicates_ = 0;
};

} // namespace peer
