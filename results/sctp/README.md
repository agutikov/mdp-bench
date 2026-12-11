# SCTP over the loopback

A record of one take, not regenerated: take it again with the command it names. **Orientation only**: one laptop (i9-14900HX, Linux 7.3), the loopback, windows of seconds. Without MDP: what the kernel's SCTP gives (`raw_sctp`) and what the baseline `sctp_msg` was tuned with ([raw-programs.md](../../docs/raw-programs.md), [baselines.md](../../docs/baselines.md)). The comparison with MDP is in [0.0.1/comparison.md](../0.0.1/comparison.md); all transports side by side at 64 B and 4 KiB are in [raw/](../raw/README.md).

## The raw level at 1 KiB

Messages of 1 KiB. CPU is the busy time of the side's CPU, the loopback's softirq included, the receiver's from a second run with a blocking receive.

| What | Messages/s (least..most) | ns a message | CPU ns, sender / receiver | Loss |
| --- | --- | --- | --- | --- |
| raw_sctp: an SCTP association | 1.64 M (1.60..1.66) | 609 | 607 / 363 | 0.00 % |

## How `raw_sctp` scales with threads

Received rate with 1 to 4 sender threads (rows) against 1 to 3 receiver threads (columns), each thread pinned to a core of its own, one window a cell. A sender thread of a loopback also runs the receive half of its datagrams in softirq on its own core. Take it again: `tools/bench/ladder.py take`.

### 64 B

| senders \ receivers | 1 | 2 | 3 |
| --- | --- | --- | --- |
| 1 | 1.80 M | 1.76 M | 0.153 M |
| 2 | 1.26 M | 3.37 M | 3.25 M |
| 3 | 0.978 M | 2.82 M | 4.68 M |
| 4 | 1.00 M | 2.44 M | 4.09 M |

### 1024 B

| senders \ receivers | 1 | 2 | 3 |
| --- | --- | --- | --- |
| 1 | 1.64 M | 1.47 M | 1.36 M |
| 2 | 1.09 M | 2.74 M | 2.72 M |
| 3 | 0.887 M | 2.44 M | 3.85 M |
| 4 | 0.964 M | 2.04 M | 3.02 M |

### 4096 B

| senders \ receivers | 1 | 2 | 3 |
| --- | --- | --- | --- |
| 1 | 0.978 M | 0.928 M | 1.01 M |
| 2 | 0.753 M | 1.74 M | 1.74 M |
| 3 | 0.643 M | 1.60 M | 2.50 M |
| 4 | 0.703 M | 1.29 M | 1.97 M |

## Tuning of `sctp_msg`, technique by technique

Each row is one technique against its base, six rounds taken alternately, the median of the received rate; `+` better beyond the threshold, `-` worse beyond it, `=` within; the threshold is twice the largest spread of the base against itself (`self-*` rows). A technique is kept when it is better beyond the threshold at a size and worse at none. Take a row again: `python3 tools/bench/ladder.py audit --table tools/bench/ladder_audit_competitors.toml --only NAME --force`.

| Row | Technique | Base | 1 KiB | 4 KiB | 64 KiB | 1 MiB | Thresholds | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `self-sctp0` | the base against itself |  | spread 7.6 % | spread 1.5 % | spread 15.1 % | spread 0.5 % | 15.3 / 2.9 / 30.1 / 1.0 % | self |
| `sctp-batch-1` | messages per call, 1 in place of 32 | `self-sctp0` | -12.1 % (=) | -8.9 % (-) | -1.9 % (=) | -0.4 % (=) | 15.3 / 2.9 / 30.1 / 1.0 % | worse beyond at some size: not kept |
| `sctp-batch-2` | messages per call, 128 | `self-sctp0` | +1.2 % (=) | +1.2 % (=) | +8.7 % (=) | +0.0 % (=) | 15.3 / 2.9 / 30.1 / 1.0 % | within at every size: not kept |
| `sctp-nodelay-1` | SCTP_NODELAY on | `self-sctp0` | -59.3 % (-) | -42.2 % (-) | +8.4 % (=) | +0.2 % (=) | 15.3 / 2.9 / 30.1 / 1.0 % | worse beyond at some size: not kept |
| `sctp-read-1` | receive buffers of 1 MiB in place of 64 KiB | `self-sctp0` | +0.6 % (=) | -0.2 % (=) | +9.6 % (=) | +0.8 % (=) | 15.3 / 2.9 / 30.1 / 1.0 % | within at every size: not kept |
| `sctp-buf-1` | socket buffers 1 MiB in place of 4 MiB | `self-sctp0` | -0.2 % (=) | +0.5 % (=) | +10.5 % (=) | -14.1 % (-) | 15.3 / 2.9 / 30.1 / 1.0 % | worse beyond at some size: not kept |
