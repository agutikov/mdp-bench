// The bytes of a data datagram on the way to the kernel: the header and the block of the payload, either copied together
// into a slot or handed over as two pieces. Operations: every data datagram sent. The answer samples the datagram as the
// kernel would read it: the header word and the first, a middle and the last bytes of the payload. The kernel's own copy
// is not here.
#include "harness.h"

#include <sys/uio.h>

#include <algorithm>
#include <array>
#include <cstring>
#include <vector>

namespace {

using microbench::digest;
using microbench::record;
using microbench::trace;

constexpr size_t header_bytes = 20;

uint64_t word(const std::byte* p, uint64_t n)
{
    uint64_t v = 0;
    std::memcpy(&v, p, std::min<uint64_t>(n, sizeof(v)));
    return v;
}

void sample(const std::byte* header, const std::byte* payload, uint64_t n, digest& d)
{
    d.add(word(header, 8));
    d.add(word(payload, n));
    d.add(word(payload + n / 2, n - n / 2));
    d.add(word(payload + (n > 8 ? n - 8 : 0), std::min<uint64_t>(n, 8)));
}

void write_header(std::byte* at, const record& r)
{
    std::memset(at, 0, header_bytes);
    std::memcpy(at, &r.id, sizeof(r.id));
    const auto size = static_cast<uint32_t>(r.size);
    std::memcpy(at + 8, &size, sizeof(size));
    std::memcpy(at + 12, &r.block, sizeof(r.block));
}

// The payloads: views into one pattern, at an offset of the message id.
std::vector<std::byte> pattern(const trace& t)
{
    uint64_t largest = 0;
    for (const record& r : t.records) {
        largest = std::max(largest, r.size);
    }
    std::vector<std::byte> v(largest + 64);
    for (size_t i = 0; i < v.size(); i++) {
        v[i] = static_cast<std::byte>(i * 31 + i / 251);
    }
    return v;
}

template<class Slot>
uint64_t replay(const trace& t, digest& d)
{
    // made once per trace and kept, so that its filling is not part of the passes that are timed
    static const trace* made_for = nullptr;
    static std::vector<std::byte> bytes;
    if (made_for != &t) {
        bytes = pattern(t);
        made_for = &t;
    }
    Slot slot(t.block_size);
    uint64_t operations = 0;
    for (const record& r : t.records) {
        if (r.kind != 's') {
            continue;
        }
        const std::byte* block = bytes.data() + r.id % 64 + r.block * t.block_size;
        slot.datagram(r, block, t.payload(r.size, r.block), d);
        operations++;
    }
    return operations;
}

struct copied
{
    std::vector<std::byte> slot;
    explicit copied(uint64_t /*block_size*/) : slot(header_bytes + 65536) {}
    void datagram(const record& r, const std::byte* block, uint64_t n, digest& d)
    {
        if (slot.size() < header_bytes + n) {
            slot.resize(header_bytes + n);
        }
        write_header(slot.data(), r);
        std::memcpy(slot.data() + header_bytes, block, n);
        asm volatile("" : : "r"(slot.data()) : "memory"); // the copy is read by the kernel: it may not be left out
        sample(slot.data(), slot.data() + header_bytes, n, d);
    }
};

struct pieces
{
    std::array<std::byte, header_bytes> header{};
    std::array<iovec, 2> iov{};
    explicit pieces(uint64_t /*block_size*/) {}
    void datagram(const record& r, const std::byte* block, uint64_t n, digest& d)
    {
        write_header(header.data(), r);
        iov[0] = { header.data(), header_bytes };
        iov[1] = { const_cast<std::byte*>(block), n };
        asm volatile("" : : "r"(iov.data()) : "memory");
        sample(
            static_cast<const std::byte*>(iov[0].iov_base), static_cast<const std::byte*>(iov[1].iov_base), iov[1].iov_len, d);
    }
};

} // namespace

int main(int argc, char** argv)
{
    static constexpr microbench::candidate candidates[] = {
        { "into_slot", "header and block copied into one send slot, as now", replay<copied> },
        { "two_pieces", "a header slot and a view into the payload, two iovecs", replay<pieces> },
    };
    return microbench::run(argc, argv, "copy", candidates, stdout);
}
