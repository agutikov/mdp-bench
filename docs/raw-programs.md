# The raw programs: `raw_mem`, `raw_mmsg`, `raw_tcp`, `raw_sctp`; `raw_mdp` and `mdp_calls`

For whoever wants to know what the kernel's path costs on this host before anything is put on it: the memory bus, UDP over the loopback with
`sendmmsg` / `recvmmsg`, TCP over the loopback with `writev`, SCTP over the loopback with `sendmmsg` / `recvmmsg` (message boundaries kept by the transport). They are **simple on purpose**: a busy loop over a pool built before the clock starts, counters,
one JSON document. They generate no data per datagram, write no header, number, time or checksum, confirm nothing and verify nothing: the sender sends what its
memory holds, the receiver lets the kernel copy the datagram into a buffer it never reads and counts. What decides the rate is an option, not a decision of the program.

The four of the kernel's path link nothing of the library and nothing of the peer (`tools/check_baselines.sh` holds it). Two further programs stand between them and the
library: [`raw_mdp`](#raw_mdp) has the library's wire format and windows and nothing else of it, and [`mdp_calls`](#mdp_calls) is a smallest application of the library. The baselines that speak the peer's payload are
[`udp_mmsg` and `tcp_framed`](../tools/bench/README.md); the ladder that sets the raw programs, iperf2 and those baselines side by side is taken by
`tools/bench/ladder.py take` ([The ladder](#the-ladder)).

| Program | Rung | Counts | Exit status |
| --- | --- | --- | --- |
| `raw_mem MODE` | 0 | blocks and bytes of copy, read or write in memory | 0; 1 when `--verify` finds the memory wrong; 2 for a bad option |
| `raw_mmsg` | 1a | sender calls, datagrams; receiver calls, empty calls, datagrams; loss = the difference | 0; 1 when a thread failed (the error is in the document); 2 for a bad option |
| `raw_tcp` | 1b | sender calls, bytes, short writes; receiver reads, bytes; loss = the difference (0 at the end of a stream) | the same |
| `raw_sctp` | 1s | sender calls, messages, short calls; receiver calls, empty calls, messages, fragments; loss = the difference (0 at the end of an association) | the same |

| `raw_mdp` | | messages delivered, the time of every thread by what it did, the delivery accounting | 0; 1 when a message did not arrive exactly once; 2 for a bad option or a failure |
| `mdp_calls` | | messages delivered, calls a message, CPU time of every thread, the delivery accounting; with `--idle` the time of a call | the same |

Every number is **orientation only** until the host is confirmed ([the state of the host](../tools/bench/README.md)); the document records no judgement of its own.

## `raw_mem`

```
raw_mem MODE [--size B] [--pool BYTES] [--threads N] [--cpus LIST] [--access seq|random] [--nt]
             [--impl memcpy|movsb|avx2] [--ahead BLOCKS] [--huge]
             [--count BLOCKS | --duration T] [--warmup T] [--verify] [--json FILE]
```

`MODE` is `copy`, `read` or `write`. A thread owns a source pool and a destination pool of `--pool` bytes each (default 256 MiB, far beyond the 36 MiB L3; 128 KiB is "in
cache"), touched once at the start. A **block** is `--size` bytes: copy `memcpy`s it, read sums its 64-bit words (the sum is kept in `read_sink`), write fills it.
`--access` walks the blocks in order or in a fixed pseudo-random order; `--nt` uses non-temporal stores (the write does not read its line first). `--count` is blocks per thread
and ends the run exactly; without it the run is a window of `--duration` after `--warmup`. `--cpus` pins thread `i` to the `i`-th CPU of the list (cyclic).
`--impl` is how a copy is made: `memcpy`, `rep movsb`, or a loop of 32-byte vector moves; `--ahead N` prefetches the lines of both pools for the block `N` ahead of the one in
hand; `--huge` asks for transparent huge pages (`madvise`, no privilege) before the pools are touched, and the document's `anon_huge_kb` says how much of the process was in huge pages
once the pools were there. None of the three changes what is copied. `--verify` compares the memory afterwards (outside the timed loop). `--json FILE` writes the document there, otherwise it goes to the standard output.

The document: `blocks`, `bytes` (per thread and in total), `window_s`, `blocks_per_s`, `payload_gbytes_per_s`, and the memory traffic the bus carries for it:
`bus_traffic_per_byte` (copy 2, or 3 when the store reads its line first; read 1; write 1 or 2) and `bus_gbytes_per_s`; `bus_gbytes_per_s_write_allocate` is the pessimistic count.

Worked example: `raw_mem copy --size 1024 --pool 64MiB --threads 2 --count 1000000 --nt` runs 2 x 1 000 000 blocks = 2 048 000 000 bytes over pools of 65 536 blocks (15.26
passes); the bus carries 2 x that, 4 096 000 000 bytes. The test of the page runs it.

## `raw_mmsg`

```
raw_mmsg [--role both|send|recv] [--listen HOST:PORT] [--to HOST:PORT]
         [--iov A[,B[,C]]] [--batch N] [--send-batch N] [--recv-batch N]
         [--send-threads S] [--recv-threads R] [--tx-sockets K] [--rx-sockets K] [--reuseport]
         [--connected on|off] [--pool-calls N] [--sndbuf B] [--rcvbuf B] [--send-cpus LIST] [--recv-cpus LIST]
         [--recv-wait spin|wait] [--recv-bytes N] [--gso SEG] [--gro] [--send-dontwait]
         [--count N | --duration T] [--warmup T] [--linger T] [--json FILE]
```

| Option | Meaning | Default |
| --- | --- | --- |
| `--role` | `both`: the loopback, receive sockets first, then the senders; `send`: only senders, to `--to`; `recv`: only receivers on `--listen` (needs `--duration`) | both |
| `--iov` | sizes of the 1 to 3 iovecs of a datagram; the payload is their sum (at most 65507) | 1024 |
| `--batch`, `--send-batch`, `--recv-batch` | datagrams per `sendmmsg` / `recvmmsg` call (1 to 1024) | 32 |
| `--send-threads`, `--recv-threads` | threads on each side | 1, 1 |
| `--tx-sockets`, `--rx-sockets` | sockets of each side, at most the threads; thread `i` uses socket `i mod K`; a sender socket `t` feeds receive socket `t mod rx-sockets` | one per thread |
| `--reuseport` | the receive sockets share one port (`SO_REUSEPORT`; the kernel picks the socket by the hash of the addresses and ports of the connection, so a sender stays on one receive socket) | off: a port each |
| `--connected` | the sender sockets are connected (no address with a datagram) | on |
| `--pool-calls` | prebuilt calls a sender thread cycles: 1 reuses the memory of one call (cache-resident), more walks more memory | 1 |
| `--sndbuf`, `--rcvbuf` | `SO_SNDBUF` / `SO_RCVBUF` requested; the document says what the kernel gave (twice, with its bookkeeping, capped by `wmem_max` / `rmem_max`, which are the host's) | the kernel's |
| `--send-cpus`, `--recv-cpus` | CPU lists, thread `i` on the `i`-th (cyclic); also the CPUs whose busy time is read | not pinned |
| `--recv-wait` | `spin`: a non-blocking loop; `wait`: blocking `recvmmsg` with `MSG_WAITFORONE` and a 100 ms timeout (so the thread's CPU is its work) | spin |
| `--recv-bytes` | receive buffer per datagram: smaller than the datagram and the kernel copies less | the payload |
| `--gso`, `--gro` | probes: `UDP_SEGMENT` (the message of `--iov` is cut into datagrams of that size) and `UDP_GRO` (several datagrams in one received message) | off |
| `--send-dontwait` | `MSG_DONTWAIT` on every send; a full buffer is counted as `eagain` | off |
| `--count` | datagrams per sender thread, then stop (a multiple of the datagrams of a message with `--gso`); the rates of the document are then of the whole run | 0: a window |
| `--duration`, `--warmup` | the window, taken after the warm-up | 3s, 500ms |
| `--linger` | how long the receivers wait for the queues to empty after the senders stopped | 200ms |

The document: `config` (every option as parsed, the buffers the kernel gave, the ports), `window_s`, then

| Counter | Meaning |
| --- | --- |
| `send.calls`, `send.datagrams`, `send.bytes` | calls the kernel accepted, datagrams it took (the sum of the returns), their payload |
| `send.threads[].partial`, `eagain`, `errors`, `error` | calls that returned fewer than asked; `EAGAIN`/`ENOBUFS` returns (repeated); any other failure (ends the thread, named) |
| `recv.calls`, `recv.empty_calls`, `recv.datagrams`, `recv.bytes` | `recvmmsg` calls, those that returned nothing, datagrams taken, their payload (derived, or counted with `--gso`/`--gro`) |
| `lost`, `lost_in_window` | datagrams sent and not counted, over the run and over the window: **the loss is reported, not hidden** |
| `window.*` | the counters inside the window; `rates.*`: datagrams a second sent and received, payload GB/s, datagrams per call on each side |
| `cpu`, `cpu_busy` | thread CPU of each side from the thread clocks, and the busy time of the pinned CPUs from `/proc/stat` (**softirq included**: on a loopback the receive half of a send runs in the sender's context and the thread clock does not count it) |

Worked examples (each is a case of `tests/bench/test_raw.py`):

* `raw_mmsg --iov 20,4096 --batch 32 --count 1000`: a datagram is two iovecs, 20 B and 4096 B, payload 4116 B. `send.calls` 32 (31 of 32 datagrams and one of 8), `send.datagrams`
  1000, `send.bytes` 4 116 000; `recv.datagrams` + `lost` = 1000.
* `--send-threads 2 --recv-threads 2 --count 500`: two sender sockets, two receive sockets on two ports, sender `i` feeds receive socket `i`; `send.datagrams` 1000, 500 per thread. With
  `--reuseport` there is one port and the split of the receivers is the kernel's (both senders may land on one receiver); the sum is exact. With `--tx-sockets 1` both senders share
  a socket; with `--rx-sockets 1` both receivers read one.
* `--gso 1200 --iov 4800 --batch 8 --count 64`: a message of 4800 B becomes 4 datagrams of 1200 B; 64 datagrams are 16 messages in 2 calls of 8. With `--gro` the receiver may be handed
  fewer, longer messages; it counts `ceil(length / segment)` of each.
* `--role send --to 127.0.0.1:PORT --count 20000` against a socket nobody reads: `send.datagrams` is exactly 20000, the socket keeps what fits and drops the rest, and the loss
  is that socket's (the sender cannot know it).

## `raw_tcp`

```
raw_tcp [--iov A[,B[,C]]] [--batch N] [--send-threads S] [--recv-threads R] [--conns C] [--call writev|sendmsg]
        [--sndbuf B] [--rcvbuf B] [--nodelay on|off] [--read-bytes N] [--rcvlowat N] [--recv-wait spin|wait]
        [--send-cpus LIST] [--recv-cpus LIST] [--count N | --duration T] [--warmup T] [--json FILE]
```

The same shape on a stream, in the process (a listener on the loopback, `--conns` connections). A *message* is 1 to 3 iovecs; a call writes `--batch` messages as one `writev` (or
`sendmsg`), at most 1024 iovecs in all; the default `--batch 0` is 512 messages, or as many as 1024 iovecs allow (341 of three iovecs). **There is no framing**: the receiver does not know where a message ends, a short write is counted in bytes and the next call starts again from the
pool. The receiver reads `--read-bytes` at a time (`spin`: non-blocking). `--rcvlowat N` is `SO_RCVLOWAT` on the receiving sockets: a read waits until `N` bytes are queued (the end of the stream
releases what is left), so the receiver is not woken for every message; with one write a message it is the difference between a sender that pays a wake-up for each message and one that does not. Connections `C` are at most the smaller of the thread counts (default that); sender thread `i` writes
connection `i mod C` and receiver thread `j` reads it `j mod C`. `--count` is messages per sender thread. At the end the senders shut their connections down and the receivers read
to the end: **`send.bytes` = `recv.bytes` exactly and `lost` is 0**. The rate of a stream is `recv_messages_per_s` = bytes over the message size. The counters are `send.calls`, `bytes`,
`partial` (short writes) and `recv.reads`, `empty_reads`, `bytes`; `cpu` and `cpu_busy` as above.

Worked example: `raw_tcp --iov 4096 --batch 4 --count 100`: a call is 16 384 B, `send.bytes` 409 600 and `recv.bytes` 409 600, `send.calls` 25 when every write is whole (more when one is short),
`recv.reads` at least 7 (409 600 / 65 536 = 6.25), `lost` 0.

## `raw_sctp`

```
raw_sctp [--iov A[,B[,C]]] [--batch N] [--send-threads S] [--recv-threads R] [--conns C] [--streams N]
         [--sndbuf B] [--rcvbuf B] [--nodelay on|off] [--recv-bytes N] [--recv-wait spin|wait]
         [--send-cpus LIST] [--recv-cpus LIST] [--count N | --duration T] [--warmup T] [--json FILE]
```

The shape of `raw_mmsg` on SCTP associations of the one-to-one style (`SOCK_STREAM`, `IPPROTO_SCTP`; the kernel's, the header `netinet/sctp.h` of `lksctp-tools`, no library; the
host needs the `sctp` module, which loads on demand). A *message* is 1 to 3 iovecs of at most 65 535 B in all; **the transport keeps the boundaries**, so a call is `--batch` messages
as one `sendmmsg` and the receiver takes them with `recvmmsg` into buffers of `--recv-bytes` (default the message) it never reads. With `--streams N` > 1 the messages of the pool
go round robin over the `N` streams of the association (`SCTP_SNDINFO`); the streams are negotiated at the handshake. `--nodelay` is `SCTP_NODELAY`: `off` (the default) lets the stack bundle chunks into
packets, `on` sends each chunk at once; bundling gives two to three times the rate at 64 B, 1 KiB and 4 KiB on the host of the repository's takes. `--conns` is as in `raw_tcp` (default the smaller of the thread counts); sender thread `i` writes association `i mod C`, receiver thread `j` reads it `j mod C`.
`--count` is messages per sender thread. At the end the senders shut their associations down and the receivers read to the end: **`send.messages` = `recv.messages` and `lost` is 0**.
A message is counted in `recv.messages` when a piece carries the end-of-record flag; the pieces before it (a `--recv-bytes` smaller than the message) are counted in `recv.fragments`. Counters:
`send.calls`, `messages`, `bytes`, `partial` (short calls); `recv.calls`, `empty_calls`, `messages`, `fragments`, `bytes`; `window`, `rates`, `cpu`, `cpu_busy` as in `raw_mmsg`, and `sctp_stack`: the differences over the run of `FastRetransmits`, `T3Retransmits`, `T3RtxExpireds` and `DelaySackExpireds` of `/proc/net/sctp/snmp`
(host-wide; nothing else should use SCTP while it runs). **The buffers default to 4 MiB** (`--sndbuf 0 --rcvbuf 0` is the kernel's default): at the default window the receiver drops, the sender
retransmits and waits out a retransmission timer (the minimum is a second, `net.sctp.rto_min`), so a run was either about 570 000 messages a second at 1 KiB or a fraction of that. A non-zero
`t3_expireds` says the window holds such a stall. The kernel caps the buffers at `rmem_max` / `wmem_max` (the owner's to raise).

Worked example: `raw_sctp --iov 1000 --batch 8 --count 100`: `send.messages` 100, `send.bytes` 100 000, `send.calls` 13 (twelve of 8 and one of 4) when no call is short, `recv.messages` 100,
`recv.fragments` 0, `lost` 0; with `--recv-bytes 100` the same run reads each message in ten pieces: `recv.messages` 100 and `recv.fragments` 900.

SCTP carries a CRC-32c in every packet. On the loopback the kernel's interface offers the checksum offload (`ethtool -k lo`: `tx-checksum-sctp: on [fixed]`), so it is not computed there: a
real link may cost more per packet, and whether its interface offloads it (`ethtool -k IFACE | grep sctp`) is for the owner to read; the program changes nothing of the host.

## `raw_mdp`

One pair over the loopback in one process: the library's header and confirmation codec, its sender window (retention, retransmission deadlines, watermark) and its receiver window
(duplicate detection, confirmation entries and their repeats), linked from `libmdp`; one peer a side, messages of 1 KiB and one block; no connect, hello, stop or restart, no queues
between threads but what a form says. It answers what the protocol itself costs on the kernel's path, and what each piece a library puts around it adds. x86 only (it reads the time
stamp counter).

```
raw_mdp [--form inline|threads] [--split-tx] [--split-rx] [--protocol on|off]
        [--tx-copy] [--rx-view] [--rx-copy] [--fill stamp|full] [--clock batch|datagram] [--stats batch|datagram]
        [--heap] [--lock] [--events] [--events-batch] [--checksum]
        [--segments N] [--calls N] [--flight N] [--span N] [--announce N] [--conf-min N]
        [--drop N] [--early N] [--rto-ms MS] [--ring N] [--consume-ns NS] [--slow hold|drop] [--idle spin|sleep]
        [--count N | --duration T] [--warmup T] [--cpus LIST] [--json FILE]
```

| Option | Meaning | Default |
| --- | --- | --- |
| `--form` | `inline`: one thread a side is the application and the protocol. `threads`: an application thread and a protocol thread that owns all protocol state and the socket, joined by single-producer single-consumer rings | inline |
| `--split-tx`, `--split-rx` | threads: one more thread that only calls `sendmmsg`, or only `recvmmsg` | off |
| `--protocol` | `off`: the header is written and read, nothing is kept, confirmed or sent again (inline only) | on |
| `--tx-copy`, `--rx-view`, `--rx-copy` | the application's bytes are copied into the datagram slot; (inline) the message is read where it was received, not copied out; (threads) the application copies each message into a buffer of its own | off |
| `--fill` | `stamp`: 8 bytes of a message are written and read; `full`: all of it | stamp |
| `--clock`, `--stats` | a clock read, and the counters of instance and peer (relaxed atomic adds), once a batch or for every datagram | batch |
| `--heap`, `--lock`, `--events`, `--events-batch` | for every message: an allocation on both sides; an uncontended mutex on both sides; an event in a queue under a mutex with a notification (or all events of one read under one lock) | off |
| `--checksum` | CRC-32C of every datagram | off |
| `--segments`, `--calls` | datagrams to one `UDP_SEGMENT` message; messages to one `sendmmsg` | 62, 8 |
| `--flight`, `--span`, `--announce`, `--conf-min` | datagrams unconfirmed at most; ids ahead of the watermark at most (the send slots); the watermark is sent every so many ids; entries that wait before confirmations go while data keeps coming | 2048, 8192, 1024, 0 |
| `--drop`, `--early`, `--rto-ms` | the receiver drops every Nth data datagram; an id is sent again at once when ids so far above it are confirmed (0: only by the timer); the retransmission timeout | 0, 0, 200 |
| `--ring`, `--consume-ns`, `--slow` | the delivery ring; the consumer takes so long a message; a ring over half full holds the confirmations back (`hold`), or a message that finds it full is dropped unconfirmed (`drop`) | 16384, 0, hold |
| `--idle` | a protocol thread with nothing to do spins, or sleeps on its socket (100 us) | spin |
| `--count` | messages, then end; without it a window of `--duration` after `--warmup` | 0, 3s, 1s |
| `--cpus` | the CPUs of the threads tx-protocol, rx-protocol, tx-app, rx-app, tx-send, rx-drain in this order | not pinned |

The document: `config`; `rates` (messages a second in the window, datagrams a call on each side, confirmation datagrams a message); `accounting` (`all_once` with `sent`, `delivered`,
`missing`, `repeated`, `foreign`, `damaged`, `timed_out`); `loss` (datagrams injected and dropped by the kernel, sent again by the timer and early, duplicates, a full delivery ring);
and for every thread `busy` (the share of its time it found something to do), `ns` (that time for a delivered message) and `ns` split into `app`, `intake`, `build`, `send`, `recv`,
`handle`, `confirm`, `timer`. **`all_once` is the verdict**: every id from 1 to `sent` reached the consumer exactly once. With `--protocol off` nothing is sent again, so loss shows
there and the exit status does not depend on it.

Worked examples (cases of `tests/bench/test_raw_mdp.py`): `raw_mdp --count 20000` ends with `sent` = `delivered` = 20000 and `all_once`; `raw_mdp --count 20000 --drop 100 --early 64`
the same with 1 datagram in 100 dropped and repaired; `raw_mdp --count 1000 --protocol off --drop 10` reports `missing` 100, `delivered` 900 and `all_once` false.

## `mdp_calls`

Two processes with one `mdp::context` each, through the public headers only: messages of `--size` (1 KiB) one way with `--window` of them not completed. The sender writes the id into the first
8 bytes, the receiver reads them and records them.

```
mdp_calls [--send one|batch|list|claim|claim-message] [--done events-wait|events-poll|state|states|completed] [--recv wait|poll|one|take|take-linearize]
          [--size BYTES] [--block BYTES] [--config KEYS] [--filter] [--drop N] [--consume-ns NS] [--snapshot-ms MS] [--window N]
          [--count N | --duration T] [--warmup T] [--json FILE]
mdp_calls --idle [--config KEYS] [--count N] [--json FILE]
```

| Option | Meaning | Default |
| --- | --- | --- |
| `--send` | `send(peer, payload)`; `send_batch()` of 62; `send(peers, payload)` with a list of one; `claim()` and `commit()` of 62 slots of a `batch_sender`, into each of which the application writes the id and nothing else; `claim-message`: `claim_message()` and `commit_message()` of a message of `--size`, the id written into its first block | one |
| `--done` | how the sender learns that a message ended: `poll_events()` waiting or polling, `message_state()` of the oldest, `message_states()` of the 62 oldest; `completed()` of the batch sender, which goes with `--send claim` and `claim-message` and is their only way | events-wait |
| `--recv` | `receive()` of up to 256 waiting or polling, or of one message a call; `take()` of up to 256 views and `release()` of a `batch_receiver`, the first block read in place; `take-linearize`: the same, then `linearize()` of each view into the application's buffer | wait |
| `--size`, `--block` | bytes of a message (at least 8: the id is in them; with `--send claim` at most one block); `block_size` of both contexts (0: the library's) | 1024, 0 |
| `--config`, `--filter`, `--drop` | configuration keys of both contexts; a packet filter that lets everything through; (the receiver's filter) every Nth data datagram is dropped | none |
| `--consume-ns` | the receiving application spends this long on every message it received (a busy wait) | 0 |
| `--snapshot-ms` | both applications also call `stats_snapshot()` this often | 0 |
| `--window` | messages not completed | 4096 |
| `--idle` | no traffic: every member function of `mdp::context`, `batch_sender`, `batch_receiver` and `message_claim`, and `linearize()`, that is not the data path, timed (the batch calls: the cases with nothing to do; the calls of a message of several blocks at 8 and at 256 blocks) on a context with one connected peer; `--count` is then the calls of each | off |

The document of a traffic run: `config`, `functions`, `rates`, `accounting` (`all_once`: every message sent arrived exactly once and every one ended as delivered) and for each
process `cpu_ns_per_message` of every thread (`app`, `mdp-engine`; `/proc/self/task/*/schedstat`, inside the window) and `calls_per_message`. `--idle`: `calls`, each with
`function`, `note`, `ns` and how often it was called. A traffic run also has `copies_bytes_per_message` (what the library copied a message, from its statistics: `in`, `placed`, `out`, `linearized`) and `repair`, counted over the whole run: `injected` (datagrams the receiver's filter dropped), `resent`
(data datagrams sent again), `resent_early` (data datagrams decided to be sent again before their timer; 0 with a library that has no such counter) and `queue_full` (messages dropped at a full delivery
queue). The threads are not pinned: pin the run with `taskset`.

`tests/bench/test_mdp_calls.py` holds the accounting and that **every public member function of `mdp::context`, `mdp::batch_sender`, `mdp::batch_receiver` and `mdp::message_claim`, and `mdp::linearize()`, is measured by this
program**: a function the library gains fails the test until it has its run or its row.

## Measuring with them

* Mains power online, platform profile and governor `performance`, nothing else running; the host is never changed by the programs (the socket buffers are limited by `rmem_max` /
  `wmem_max`; `sudo sysctl -w net.core.rmem_max=...` is the owner's command, as is busy polling).
* Pin the threads (`--send-cpus`, `--recv-cpus`) to performance cores that are not siblings of each other and not CPU 0 (interrupts); on the host of the repository's takes
  `--send-cpus 2 --recv-cpus 4` is the pair.
* A spinning receiver is a full core by construction; for the CPU of the receiving work take the same cell with `--recv-wait wait`.
* Read `lost` and the datagrams per call on both sides with the rate: a receiver that takes one datagram a call is keeping up with a sender that is the bound, and a loss means the buffer
  was the bound.

## The ladder

`python3 tools/bench/ladder.py take` takes everything the ladder of raw limits is made of, in one command: it first builds what it needs from the committed trees (this build, the builds with
each allocator, with `sender_window=map`, with the probes of two costs, and with symbols for the profile), so that nothing is built while it measures; then

* the rungs at 64 B, 1 KiB and 4 KiB (`raw_mem`, `raw_mmsg`, `raw_tcp`, `raw_sctp` with their grids of threads, iperf2 and iperf3 (TCP, SCTP) with the same sizes, `udp_mmsg` and `tcp_framed`):
  `results/ladder/ladder.json`;
* the **memory** at 1 KiB and above (`tools/bench/ladder_memory.py`, `ladder.py take --rungs m`): `raw_mem` copying blocks of 64 B to 1 MiB through pools far beyond the caches by 1 to 32
  threads (one per core, the performance cores first, then the efficiency cores, then the second hardware thread of each performance core), in cache, a pass that only reads and one that only
  writes, and what limits one thread at 1 KiB (order of the blocks, blocks fetched ahead, `rep movsb`, vector moves, stores around the cache, huge pages, a pool in the L3); three rounds,
  the cells in the reverse order in the second: `results/ladder/memory.json`;
* the **levels** at 1 KiB, and the library at 4 KiB: the raw path with segmentation and coalescing, `raw_mdp` with its switches, `mdp_calls`, `mdp_peer` over its settings, every case under the
  same conditions, three rounds one after the other (the list and the conditions: `tools/bench/ladder_levels.py`): `results/ladder/levels.json`;
* the totals of many pairs and of many senders into one receiver (`tools/profile/probe_pairs.py`): `results/ladder/pairs.json`;
* where the library's time goes at one way 1 KiB: the profile `oneway_1k_consume_window4096_defaults` of `tools/profile/configs_1k.toml` with the waits of `tools/profile/send_side.py`,
  under `results/profiles/`.

Mains power is read before and after each cell and a cell that saw it offline is thrown away; before a cell of the levels the run waits while something else keeps the CPUs busy, and records the
share. Nothing else should run meanwhile. `--rungs k --only s-reliable,keys --merge` takes chosen cases or groups again into the committed file.
`ladder.py ab PROGRAM --a ARGS --b ARGS` takes two settings alternately and prints the delta of the medians, the ratios within the pairs and their spread; `ladder.py audit` runs the table of
techniques of `tools/bench/ladder_audit.toml` (each against its base, six rounds, the threshold from the base against itself).
