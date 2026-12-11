# The baselines: `tcp_framed`, `udp_mmsg`, `sctp_msg`

For whoever wants to measure a message protocol against what the kernel gives without one. Three programs, each a transport of the kernel with the thinnest framing that carries
messages: **`tcp_framed`** (a 4-byte length in front of each message on a TCP stream), **`udp_mmsg`** (a datagram a message, or several for a larger one, `sendmmsg` / `recvmmsg`) and
**`sctp_msg`** (a message an SCTP `sendmsg`, the boundaries kept by the transport). They speak the test payload of `mdp_peer` ([peer.md](peer.md)): the same header, fill and checksum,
the same per-source sequence rules, the same verdicts and the same summary, statistics and CSV series, so that a run of a baseline and a run of `mdp_peer` are read by the same tools. They link
nothing of the library (`tools/check_baselines.sh`). They are **tuned**, not left at their first form: each technique known for its transport is a flag, judged one at a time against its
base on interleaved rounds, and the ones that raised the rate beyond the noise make **the tuned set** ([below](#what-was-tuned)). Without flags a program does what it did before
the tuning, so that a run taken earlier means the same thing; the tuned set is named on the command line.

## What each gives, and does not give

| | `tcp_framed` | `udp_mmsg` | `sctp_msg` |
| --- | --- | --- | --- |
| every message delivered | yes: the kernel retransmits, or the connection fails | **no**: a datagram that is lost is lost; the receiver counts it and the run's `loss_accounting` verdict fails | yes: the kernel |
| a message arrives whole | by the length in front of it | by a 24-byte header (chunk size, index, count, message id) and reassembly of the datagrams (at most `--reassembly-limit` bytes of incomplete messages, the oldest dropped first) | by the transport |
| a confirmation of each message to the sender | **no**: the stream's bytes are acknowledged, no message is | **no** | **no** |
| what the sender learns | at the end the receiver says how many messages it got (one more message), so that "sent" becomes "confirmed or lost" in the verdicts | the same, a report datagram repeated with the end marker until it arrives | the same |
| order between messages | total (one stream: a lost segment holds back every message after it) | none | per stream (one here) |
| flow control | the kernel's window | **none**: a sender faster than the receiver overruns its socket buffer | the kernel's window |
| rates are labelled | goodput when the verdicts pass | **wire rate**, always | goodput when the verdicts pass |

The comparison with a library that confirms each message, delivers it once and says what became of it is a comparison of different things; this page says what the baseline does not give so that the
numbers are read for what they are.

## The programs

Each has the flags of `mdp_peer`'s load ([peer.md](peer.md): `--listen`, `--dest`, `--pattern uni|reqresp`, `--profile iops|bulk`, `--size`, `--count`, `--duration`, `--warmup`, `--outstanding`, `--rate`,
`--no-verify`, `--cpu`, `--json`, `--csv`, `--verdicts`) and its own, below. `--no-verify` is the **consume form**: neither side writes or reads the payload (a message is its header), the form the
library's consume-only rows are read against. A "packet" in the statistics is a frame for `tcp_framed` and a datagram for `udp_mmsg`.

### `tcp_framed`

| Flag | Default | What |
| --- | --- | --- |
| `--batch N` | 1 | frames handed to one `writev()` (1: a call a message) |
| `--batch-bytes B` | 0 | a batch is written when it holds this many bytes (0: only `--batch` counts); it also bounds the memory a batch holds |
| `--bufsize B` | 64 KiB | bytes of one `read()` (64 B to 16 MiB; a message is taken out of the stream whatever its size) |
| `--one-iov on/off` | off | the length and the message in one buffer, one iovec a frame |
| `--recv-first on/off` | off | a read before the wait, a `poll` only when nothing is there |
| `--direct-read on/off` | off | the body of a message that is at least a read goes into the buffer the message is put together in, not through the read buffer |
| `--lowat B` | 0 | `SO_RCVLOWAT` of the receiving sockets until the stream goes idle for 5 ms (0: not set) |
| `--quickack on/off` | off | `TCP_QUICKACK` after every read |
| `--epoll on/off` | off | `epoll_wait` in place of `poll` |
| `--cork`, `--nodelay on/off`, `--sndbuf B`, `--rcvbuf B` | off, on, kernel's, kernel's | `TCP_CORK` around a batch, `TCP_NODELAY`, the socket buffers |

One connection a pair, one thread. With no flags: a call a frame, reads of 64 KiB, `poll`. **The tuned set**: `--batch 512 --batch-bytes 1MiB --one-iov true`.

### `udp_mmsg`

| Flag | Default | What |
| --- | --- | --- |
| `--batch N` | 32 | datagrams of one `sendmmsg()` / `recvmmsg()` call (1: unbatched) |
| `--chunk B` | 1024 | payload bytes of a datagram; a larger message is cut into several, each behind the header |
| `--gso N` | 1 | up to N datagrams of a connected sender, of one size and following each other, become one message of the kernel cut by `UDP_SEGMENT` (1: not used) |
| `--gro on/off` | off | `UDP_GRO`: the receiving kernel may hand datagrams over joined; they are split again here and counted one by one |
| `--rcvbuf B`, `--sndbuf B` | 4 MiB | socket buffers |
| `--reassembly-limit B` | 64 MiB | bytes of incomplete messages kept |

The sender's socket is connected to its destination and the receiver reads before it waits. **The tuned set**: `--batch 248 --gso 62 --gro true`; for messages of 1 MiB the datagram of `--chunk 64000` with `--batch 16` (the receive buffer of 4 MiB holds 65 such datagrams, a call of more loses them, and a datagram that large is not cut by the kernel). `--chunk` is the datagram's payload: 8 KiB in the comparison's main rows. The messages a call holds are at most `--batch` and at most 16 MiB.

### `sctp_msg`

| Flag | Default | What |
| --- | --- | --- |
| `--batch N` | 32 | messages of one `sendmmsg()` / `recvmmsg()` call |
| `--batch-bytes B` | 1 MiB | a batch is sent when it holds this many bytes |
| `--bufsize B` | 64 KiB | each receive buffer; a larger message comes in pieces, the last with `MSG_EOR`, and is put together |
| `--nodelay on/off` | off | `SCTP_NODELAY`: off lets the stack bundle chunks into packets |
| `--sndbuf B`, `--rcvbuf B` | 4 MiB | at the kernel's own the receiver drops and the sender waits out a retransmission timer (`net.sctp.rto_min`, 1000 ms), which no throughput can stand |

The defaults are the tuned set: the audit found none of the other flags better beyond the noise. A message that does not fit the send buffer fails the run (`--sndbuf`). The CRC-32c of SCTP is not computed on the loopback; a real link may.

## What was tuned

The audit of every technique, one row each with its base, its thresholds and its verdict, is a table taken by `tools/bench/ladder.py audit --table tools/bench/ladder_audit_competitors.toml` (the rules of
the judge are the head of that file; the figures of version 0.0.1: [TCP](../results/tcp/README.md), [UDP](../results/udp/README.md), [SCTP](../results/sctp/README.md)). The techniques of the raw programs, which these three share in part, are in [raw-programs.md](raw-programs.md).
Not built: a thread for the payload apart from the thread that does the I/O (the account of a run is one object read by the ticker), `MSG_ZEROCOPY` (on the loopback the packet is copied at
delivery), busy polling (the loopback has no queue to poll), `io_uring` and kernel bypass.

## Taking a run

```
build/bench-release/tools/bench/tcp_framed --listen 127.0.0.1:9000 --expect-sources 1 --quiet --cpu 4 --profile iops --json rx.json &
build/bench-release/tools/bench/tcp_framed --dest 127.0.0.1:9000 --quiet --cpu 2 --profile iops --size 1KiB --duration 5s --warmup 1s --json tx.json
```

The receiver's `msgs_per_s` is the delivered rate; both summaries carry the verdicts of the run (`--verdicts FILE`). `tools/bench/baseline.py KIND` runs a pair with the collectors attached and writes a
run record; `tools/bench/ladder_competitors.py take` takes them beside `mdp_peer` and `mdp_calls` under one set of conditions. The tests (`tests/bench/run_bench_tests.py`) run every flag one-way and as
request/response and count, never time.
