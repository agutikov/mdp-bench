# TCP over the loopback

A record of one take, not regenerated: take it again with the command it names. **Orientation only**: one laptop (i9-14900HX, Linux 7.3), the loopback, windows of seconds. Without MDP: what the kernel's TCP gives (`raw_tcp`) and what the baseline `tcp_framed` was tuned with ([raw-programs.md](../../docs/raw-programs.md), [baselines.md](../../docs/baselines.md)). The comparison with MDP is in [0.0.1/comparison.md](../0.0.1/comparison.md); all transports side by side at 64 B and 4 KiB are in [raw/](../raw/README.md).

## The raw level at 1 KiB

Messages of 1 KiB. CPU is the busy time of the side's CPU, the loopback's softirq included, the receiver's from a second run with a blocking receive.

| What | Messages/s (least..most) | ns a message | CPU ns, sender / receiver | Loss |
| --- | --- | --- | --- | --- |
| raw_tcp: a stream, 512 messages a writev, no framing | 12.96 M (12.93..14.06) | 77 | 77 / 51 | 0.00 % |

## How `raw_tcp` scales with threads

Received rate with 1 to 4 sender threads (rows) against 1 to 3 receiver threads (columns), each thread pinned to a core of its own, one window a cell. A sender thread of a loopback also runs the receive half of its datagrams in softirq on its own core. Take it again: `tools/bench/ladder.py take`.

### 64 B

| senders \ receivers | 1 | 2 | 3 |
| --- | --- | --- | --- |
| 1 | 56.09 M | 52.15 M | 51.65 M |
| 2 | 54.87 M | 106.36 M | 106.26 M |
| 3 | 54.41 M | 108.03 M | 159.88 M |
| 4 | 55.35 M | 107.99 M | 160.08 M |

### 1024 B

| senders \ receivers | 1 | 2 | 3 |
| --- | --- | --- | --- |
| 1 | 12.96 M | 11.82 M | 12.59 M |
| 2 | 13.09 M | 24.98 M | 24.46 M |
| 3 | 12.65 M | 25.21 M | 36.55 M |
| 4 | 12.68 M | 25.10 M | 36.05 M |

### 4096 B

| senders \ receivers | 1 | 2 | 3 |
| --- | --- | --- | --- |
| 1 | 3.52 M | 3.20 M | 3.22 M |
| 2 | 3.34 M | 6.61 M | 6.50 M |
| 3 | 3.43 M | 6.64 M | 9.94 M |
| 4 | 3.42 M | 6.70 M | 7.93 M |

## Tuning of `tcp_framed`, technique by technique

Each row is one technique against its base, six rounds taken alternately, the median of the received rate; `+` better beyond the threshold, `-` worse beyond it, `=` within; the threshold is twice the largest spread of the base against itself (`self-*` rows). A technique is kept when it is better beyond the threshold at a size and worse at none. Take a row again: `python3 tools/bench/ladder.py audit --table tools/bench/ladder_audit_competitors.toml --only NAME --force`.

| Row | Technique | Base | 1 KiB | 4 KiB | 64 KiB | 1 MiB | Thresholds | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `self-tcp0` | the base against itself |  | spread 2.3 % | spread 1.6 % | spread 45.8 % | spread 2.0 % | 4.6 / 3.2 / 91.6 / 4.0 % | self |
| `self-tcp1` | the base against itself |  | spread 1.1 % | spread 2.0 % | spread 11.4 % | spread 34.8 % | 2.1 / 4.0 / 22.8 / 69.5 % | self |
| `self-tcp0v` | the base against itself |  | spread 1.4 % | spread 1.8 % | spread 0.3 % | spread 0.2 % | 2.8 / 3.6 / 0.6 / 0.5 % | self |
| `self-tcp1v` | the base against itself |  | spread 4.0 % | spread 3.2 % | spread 3.5 % | spread 0.6 % | 8.1 / 6.5 / 7.0 / 1.1 % | self |
| `tcp-batch-1` | frames per writev, 1 to 128, a batch of at most 1 MiB | `self-tcp0` | +1245.0 % (+) | +471.3 % (+) | +30.4 % (=) | -0.5 % (=) | 4.6 / 3.2 / 91.6 / 4.0 % | better beyond at some size, worse at none: **kept** |
| `tcp-iov-1` | the header and the message in one buffer, one iovec a frame | `self-tcp1` | +13.4 % (+) | +6.7 % (+) | -4.4 % (=) | -0.7 % (=) | 2.1 / 4.0 / 22.8 / 69.5 % | better beyond at some size, worse at none: **kept** |
| `tcp-recv-1` | read before the wait, wait only when nothing is there | `self-tcp1` | -0.3 % (=) | +0.2 % (=) | +0.0 % (=) | +6.0 % (=) | 2.1 / 4.0 / 22.8 / 69.5 % | within at every size: not kept |
| `tcp-direct-1` | the body of a message of at least a read read into the message's own buffer | `self-tcp1` | +0.0 % (=) | +0.3 % (=) | +0.3 % (=) | +12.8 % (=) | 2.1 / 4.0 / 22.8 / 69.5 % | within at every size: not kept |
| `tcp-read-1` | read size 256 KiB in place of 64 KiB | `self-tcp1` | -0.1 % (=) | +0.2 % (=) | -1.4 % (=) | +8.6 % (=) | 2.1 / 4.0 / 22.8 / 69.5 % | within at every size: not kept |
| `tcp-read-2` | read size 1 MiB | `self-tcp1` | +0.1 % (=) | +0.2 % (=) | +0.4 % (=) | -15.4 % (=) | 2.1 / 4.0 / 22.8 / 69.5 % | within at every size: not kept |
| `tcp-direct-2` | direct read with the read size 256 KiB | `self-tcp1` | +0.2 % (=) | +0.0 % (=) | -1.5 % (=) | +13.9 % (=) | 2.1 / 4.0 / 22.8 / 69.5 % | within at every size: not kept |
| `tcp-lowat-1` | SO_RCVLOWAT 64 KiB until the stream goes idle | `self-tcp1` | -3.0 % (-) | +1.1 % (=) | +2.3 % (=) | +0.2 % (=) | 2.1 / 4.0 / 22.8 / 69.5 % | worse beyond at some size: not kept |
| `tcp-ack-1` | TCP_QUICKACK after every read | `self-tcp1` | -5.2 % (-) | +1.9 % (=) | -0.6 % (=) | -7.2 % (=) | 2.1 / 4.0 / 22.8 / 69.5 % | worse beyond at some size: not kept |
| `tcp-poll-1` | epoll_wait in place of poll | `self-tcp1` | -0.8 % (=) | -1.3 % (=) | -1.4 % (=) | +0.2 % (=) | 2.1 / 4.0 / 22.8 / 69.5 % | within at every size: not kept |
| `tcp-buf-1` | socket buffers 4 MiB | `self-tcp1` | +0.7 % (=) | -0.2 % (=) | -6.2 % (=) | -0.4 % (=) | 2.1 / 4.0 / 22.8 / 69.5 % | within at every size: not kept |
| `tcp-cork-1` | TCP_CORK around every batch | `self-tcp1` | -1.5 % (=) | -2.7 % (=) | -1.2 % (=) | +0.5 % (=) | 2.1 / 4.0 / 22.8 / 69.5 % | within at every size: not kept |
| `tcp-nodelay-1` | TCP_NODELAY off | `self-tcp1` | -0.3 % (=) | -0.1 % (=) | +0.7 % (=) | -0.6 % (=) | 2.1 / 4.0 / 22.8 / 69.5 % | within at every size: not kept |
| `tcp-batch-2` | a batch of at most 256 KiB in place of 1 MiB | `self-tcp1` | +0.2 % (=) | -6.0 % (-) | -2.0 % (=) | +0.6 % (=) | 2.1 / 4.0 / 22.8 / 69.5 % | worse beyond at some size: not kept |
| `tcp-batch-3` | a batch of at most 64 KiB | `self-tcp1` | -12.7 % (-) | -26.5 % (-) | -21.6 % (=) | -0.2 % (=) | 2.1 / 4.0 / 22.8 / 69.5 % | worse beyond at some size: not kept |
| `tcp-batch-4` | 512 frames of at most 1 MiB, in place of 128 | `self-tcp1` | +6.7 % (+) | -0.2 % (=) | -6.7 % (=) | +0.3 % (=) | 2.1 / 4.0 / 22.8 / 69.5 % | better beyond at some size, worse at none: **kept** |
| `tcp-batch-1v` | frames per writev, with the payload written and checked | `self-tcp0v` | +237.9 % (+) | +62.3 % (+) | +5.0 % (+) | -0.1 % (=) | 2.8 / 3.6 / 0.6 / 0.5 % | better beyond at some size, worse at none: **kept** |
