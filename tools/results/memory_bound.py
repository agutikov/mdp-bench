#!/usr/bin/env python3
"""memory_bound.py: the memory-bus ceiling of a message rate, results/0.0.1/memory-ceiling.md.

    tools/results/memory_bound.py            rewrites the page
    tools/results/memory_bound.py --check    fails when the page is not what the inputs below give
    tools/results/memory_bound.py --print    prints it

The model: the bus moves `BUS_BYTES_PER_TRANSFER` bytes per transfer on each channel at `MEGATRANSFERS` MT/s and is
saturated to the last byte. Copies of the library and of the benchmark's peer are taken away; the kernel's copies stay (the
kernel is not changed). Traffic to memory per payload byte, counted in bytes read or written:

    generator writes the payload once                         1 write
    kernel, send: copies it into the packet buffer            1 read  + 1 write
    loopback: the packet buffer moves to the receiving socket 0
    kernel, receive: copies it into the user's buffer         1 read  + 1 write
    consumer reads it once                                    1 read

which is 6; a write that first reads its cache line (write-allocate) costs one more for each of the three writes: 9.
When the benchmark only consumes messages (the generator does not write a payload, the consumer does not read it), the
first and the last line are gone: 4, and 6 with write-allocate (two writes).
Headers per datagram, each touch counted once: the library's header (20 B) is written by the sender, read by the kernel's
send copy, written into the packet buffer, read by the receive copy, written into the user's buffer and read by the library
(6 touches); the kernel's IP and UDP headers (28 B) are written on send and read on receive (2 touches). The packet buffer's
own bookkeeping is not counted.
"""

import sys
from pathlib import Path

MEGATRANSFERS = 5600          # DDR5, configured speed of both modules (dmidecode -t memory)
CHANNELS = 2                  # one module per channel
BUS_BYTES_PER_TRANSFER = 8    # 64 bits per channel
TRAFFIC_PER_PAYLOAD_BYTE = 6
TRAFFIC_PER_PAYLOAD_BYTE_WRITE_ALLOCATE = 9
CONSUME_ONLY_TRAFFIC = 4
CONSUME_ONLY_TRAFFIC_WRITE_ALLOCATE = 6
LIBRARY_HEADER = 20
KERNEL_HEADERS = 28
HEADER_TRAFFIC_PER_DATAGRAM = 6 * LIBRARY_HEADER + 2 * KERNEL_HEADERS   # 6 touches of the library's header, 2 of the others
SIZES = (64, 1024, 4096, 8192, 65536, 1048576)
COPY_TRAFFIC = 2   # a copy of the library reads each byte once and writes it once
# The copies the library makes of a payload byte, by the calls (the `copies` group of the statistics): send() and receive() copy in, place and copy out; the batch
# calls take the copy in and the copy out away, claim_message() and take() on a message of several blocks leave the placement alone.
LIBRARY_COPIES = (("send(), receive()", 3), ("send(), take()", 2), ("claim_message(), take()", 1), ("claim_message(), take(), linearize()", 2))

PAGE = Path(__file__).resolve().parents[2] / "results/0.0.1/memory-ceiling.md"
LINE = 6e6  # the reference line of the 1 KiB rates: messages a second between one pair


def bus_bytes_per_s() -> float:
    return MEGATRANSFERS * 1e6 * BUS_BYTES_PER_TRANSFER * CHANNELS


def rate(size: int, traffic_per_byte: int, header: int = 0) -> float:
    """Messages per second when every message moves `size` payload bytes and one datagram."""
    return bus_bytes_per_s() / (traffic_per_byte * size + header)


def section(title: str, plain: int, allocate: int, rr: str) -> list:
    out = [
        f"**{title}** ({plain} bytes per payload byte; {allocate} with write-allocate)",
        "",
        f"| Message | One-way, {plain} bytes | with headers | {allocate} bytes (write-allocate) | Request/response, {plain} bytes |",
        "| --- | --- | --- | --- | --- |",
    ]
    for size in SIZES:
        a = rate(size, plain)
        b = rate(size, plain, HEADER_TRAFFIC_PER_DATAGRAM)
        c = rate(size, allocate)
        out.append(
            f"| {size} B | {a / 1e6:.2f} Mmsg/s, {a * size / 1e9:.2f} GB/s | {b / 1e6:.2f} Mmsg/s, {b * size / 1e9:.2f} GB/s "
            f"| {c / 1e6:.2f} Mmsg/s, {c * size / 1e9:.2f} GB/s | {a / 2e6:.2f} Mreq/s |"
        )
    return out


def copies_section() -> list:
    out = ["**With the library's own copies** (the benchmark only consumes messages: the kernel's 4 bytes per payload byte, and each copy of the library reads and writes the "
           f"byte: {COPY_TRAFFIC} more; the bus saturated to the last byte)",
           "", "| Calls | Copies of the library | Bytes per payload byte | " + " | ".join(f"{size} B" for size in SIZES) + " |",
           "| --- | --- | --- | " + " | ".join("---" for _ in SIZES) + " |"]
    for name, copies in LIBRARY_COPIES:
        traffic = CONSUME_ONLY_TRAFFIC + COPY_TRAFFIC * copies
        cells = []
        for size in SIZES:
            r = rate(size, traffic)
            cells.append(f"{r / 1e6:.3f} Mmsg/s, {r * size / 1e9:.2f} GB/s" if size < 65536 else f"{r / 1e3:.1f} kmsg/s, {r * size / 1e9:.2f} GB/s")
        out.append(f"| {name} | {copies} | {traffic} | " + " | ".join(cells) + " |")
    return out


def table() -> str:
    peak = bus_bytes_per_s() / 1e9
    lines = [
        f"Bus: {MEGATRANSFERS} MT/s x {BUS_BYTES_PER_TRANSFER} B x {CHANNELS} channels = {peak:.1f} GB/s. Header traffic per datagram: "
        f"{HEADER_TRAFFIC_PER_DATAGRAM} B.",
        "",
    ]
    lines += section("The application writes and reads the payload", TRAFFIC_PER_PAYLOAD_BYTE,
                     TRAFFIC_PER_PAYLOAD_BYTE_WRITE_ALLOCATE, "")
    lines += ["", f"Payload ceiling: {peak / TRAFFIC_PER_PAYLOAD_BYTE:.2f} GB/s ({peak / TRAFFIC_PER_PAYLOAD_BYTE_WRITE_ALLOCATE:.2f} GB/s with write-allocate). "
              f"One-way 4 KiB: **{rate(4096, TRAFFIC_PER_PAYLOAD_BYTE) / 1e6:.2f} Mmsg/s**, request/response "
              f"**{rate(4096, TRAFFIC_PER_PAYLOAD_BYTE) / 2e6:.2f} Mreq/s**.", ""]
    lines += section("The benchmark only consumes messages: no payload is generated, none is read", CONSUME_ONLY_TRAFFIC,
                     CONSUME_ONLY_TRAFFIC_WRITE_ALLOCATE, "")
    lines += ["", f"Payload ceiling: {peak / CONSUME_ONLY_TRAFFIC:.2f} GB/s ({peak / CONSUME_ONLY_TRAFFIC_WRITE_ALLOCATE:.2f} GB/s with write-allocate). "
              f"One-way 4 KiB: **{rate(4096, CONSUME_ONLY_TRAFFIC) / 1e6:.2f} Mmsg/s**, request/response "
              f"**{rate(4096, CONSUME_ONLY_TRAFFIC) / 2e6:.2f} Mreq/s**.", ""]
    lines += copies_section()
    return "\n".join(lines)


def page() -> str:
    return "\n".join([
        "# The memory-bus ceiling of a message rate",
        "",
        "Generated by `tools/results/memory_bound.py` (`--check` holds the page). **A model, not a measurement**: what the memory bus of "
        "the measured host (a laptop, DDR5) allows if it is saturated to the last byte and nothing but the copies below touches it. "
        "No measured rate of [this version](README.md) is a limit of the bus; the ceilings are lines to read rates against. What the "
        "memory gives a copy when measured is in [the ladder](ladder.md#the-memory-at-1-kib-and-above).",
        "",
        "The model: the copies of the library and of the benchmark's peer are taken away and the kernel's copies stay. Traffic to memory "
        "per payload byte: the generator writes the payload (1), the kernel copies it into the packet buffer on send (1 read, 1 write), "
        "the loopback moves the packet buffer to the receiving socket (nothing), the kernel copies it into the user's buffer on receive "
        "(1 read, 1 write), the consumer reads it (1): 6, and 9 when each of the three writes first reads its cache line "
        "(write-allocate). When the application neither writes nor reads the payload: 4, and 6 with write-allocate.",
        "",
        "## The ceilings",
        "",
        table(),
        "",
        "## Reference lines the other pages use",
        "",
        "* **4 KiB, one way**: %.2f M messages a second with the payload written and read, %.2f M without." % (
            rate(4096, TRAFFIC_PER_PAYLOAD_BYTE) / 1e6, rate(4096, CONSUME_ONLY_TRAFFIC) / 1e6),
        "* **4 KiB request/response** (two messages a request): half of that, %.2f M and %.2f M requests a second." % (
            rate(4096, TRAFFIC_PER_PAYLOAD_BYTE) / 2e6, rate(4096, CONSUME_ONLY_TRAFFIC) / 2e6),
        "* **1 KiB, one way**: %.0f M messages a second between one pair. Not derived from the model: a goal the data path was built "
        "towards, kept as the yardstick of the 1 KiB rates." % (LINE / 1e6),
        "",
        "The 4 KiB forms assume a path that carries a 4 KiB block in one datagram (MTU 9000, or the loopback); on an Ethernet of MTU 1500 "
        "the datagrams are of 1 KiB blocks.",
        "",
    ])


def main(argv) -> int:
    if "--print" in argv:
        print(page(), end="")
        return 0
    if "--check" in argv:
        if not PAGE.exists() or PAGE.read_text() != page():
            print(f"{PAGE}: not what tools/results/memory_bound.py gives; run it without --check", file=sys.stderr)
            return 1
        print("memory_bound: ok")
        return 0
    PAGE.write_text(page())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
