#pragma once

// The common part of the microbenchmarks: one executable per area, every candidate of an area behind one interface, fed
// with a trace recorded from a run of mdp_peer (record.py) and held to one condition before any number is printed: its
// answer, a digest of everything its operations returned, equals the answer of the area's reference, the first candidate.
//
//     <area> --list
//     <area> --candidate NAME [--input FILE] [--repeat N] [--json OUT] [--inputs DIR]
//     <area> --check [--inputs DIR]          every candidate on every input gives the reference's answer
//
// Without --input every trace of --inputs (default: the committed ones) is taken, one JSON object per line. Exit status 0;
// 1 an answer differs from the reference's (no number is printed for it); 2 usage, or an input that cannot be read.
//
// A trace file is text:
//
//     # microbench-trace 1
//     # sweep reqresp_loss value 1 role req          (free comments; `sweep`, `value` and `role` are read from this line)
//     # block_size 4096                              (payload bytes of a full datagram; 0: no message of several blocks)
//     s PEER ID SIZE BLOCK                           data datagram sent (a repeated ID and BLOCK: a retransmission)
//     r PEER ID SIZE BLOCK                           data datagram received
//     c PEER ID ENTRY                                confirmation entry received (its entry type of the wire format)

#include <cstdint>
#include <cstdio>
#include <optional>
#include <span>
#include <string>
#include <vector>

namespace microbench {

// Entry types of a confirmation (the wire format).
constexpr uint8_t entry_received = 0x40;
constexpr uint8_t entry_delivered = 0x08;
constexpr uint8_t entry_blocks = 0x20;

struct record
{
    char kind = 0;     // 's', 'r' or 'c'
    uint8_t entry = 0; // of 'c'
    uint32_t peer = 0; // 1, 2, ... in the order the traced process met them
    uint32_t block = 0;
    uint64_t id = 0;
    uint64_t size = 0; // of the message
};

struct trace
{
    std::string file; // without its directory
    std::string sweep, value, role;
    uint64_t block_size = 0;
    uint32_t peers = 0; // the largest peer number
    std::vector<record> records;

    // Blocks of a message, and payload bytes of one datagram of it.
    [[nodiscard]] uint64_t blocks(uint64_t size) const;
    [[nodiscard]] uint64_t payload(uint64_t size, uint64_t block) const;
};

// The trace of a file; nothing and `error` when it is not one.
std::optional<trace> read_trace(const std::string& path, std::string& error);

// FNV-1a over 64-bit words.
class digest
{
public:
    void add(uint64_t v)
    {
        for (unsigned i = 0; i < 8; i++) {
            h_ = (h_ ^ ((v >> (8 * i)) & 0xffU)) * 1099511628211ULL;
        }
    }
    [[nodiscard]] uint64_t value() const { return h_; }

private:
    uint64_t h_ = 1469598103934665603ULL;
};

struct candidate
{
    const char* name;
    const char* what;
    // Builds the candidate's structure, replays the whole trace into it, adds what every operation returned to the
    // answer and returns the number of operations (0: the trace has nothing of this area).
    uint64_t (*replay)(const trace&, digest&);
};

// The command line of an area; `out` takes what a user reads on standard output.
int run(int argc, const char* const* argv, const char* area, std::span<const candidate> candidates, std::FILE* out);

} // namespace microbench
