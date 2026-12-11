# The raw transports side by side

A record of one take, not regenerated: take it again with the command it names. **Orientation only**: one laptop (i9-14900HX, Linux 7.3), the loopback, windows of seconds. Take it again: `tools/bench/ladder.py take`. The programs: [raw-programs.md](../../docs/raw-programs.md). **Of the model**: over the ceiling of the memory bus ([ceiling.md](../memory/ceiling.md)). The 1 KiB rows are with each transport: [TCP](../tcp/README.md), [UDP](../udp/README.md), [SCTP](../sctp/README.md).

## 64 B

Model ceiling at 64 B: **350.00 M** datagrams/s (22.40 GB/s) at 4 bytes per payload byte; 233.33 M at 6.

| Rung | What | Rate /s | GB/s | CPU (cores, sender / receiver) | Of the rung above | Of the model |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | memory, one copy by one thread (pool 256 MiB per side) | 191.04 M | 12.23 | 1.00 |  | 27..41 % of the bus peak as traffic (2 to 3 bytes a byte copied), 48 % of the best copy of this size (8 threads) |
| 0 | memory, 7 threads copying, two copies per datagram | 202.33 M | 12.95 | 7.00 |  | 58 % |
| 0 | cache, one copy by one thread (pool 128 KiB per side) | 541.63 M | 34.66 | 1.00 |  | none of it on the bus (the data stays in cache); 1.4 times the best copy of this size through memory (8 threads) |
| 1a | raw_mmsg, 1 sender + 1 receiver thread | 1.29 M | 0.08 | 0.99 / 0.63 | 0.7 % of rung 0 | 0.4 % |
| 1a | raw_mmsg, UDP_SEGMENT: 8 datagrams a message, cut by the kernel (1 + 1 threads) | 2.70 M | 0.17 | 1.00 / 0.63 | 1.4 % of rung 0 | 0.8 % |
| 1a | raw_mmsg, UDP_SEGMENT and UDP_GRO: cut by the sender's kernel, coalesced at the receiver's (1 + 1 threads) | 8.56 M | 0.55 | 1.00 / 0.63 | 4.5 % of rung 0 | 2.4 % |
| 1a | raw_mmsg, best of the grid: 4 senders + 1 receivers | 3.81 M | 0.24 | 3.99 / 1.00 | 1.9 % of rung 0 (best) | 1.1 % |
| 1b | raw_tcp, 1 sender + 1 receiver thread | 56.51 M | 3.62 | 0.99 / 0.33 | 30 % of rung 0 | 16 % |
| 1b | raw_tcp, best of the grid: 4 senders + 3 receivers | 160.08 M | 10.25 | 3.03 / 3.01 | 79 % of rung 0 (best) | 46 % |
| 1s | raw_sctp, 1 sender + 1 receiver thread | 1.94 M | 0.12 | 1.00 / 0.56 | 1.0 % of rung 0 | 0.6 % |
| 1s | raw_sctp, best of the grid: 3 senders + 3 receivers | 4.68 M | 0.30 | 2.99 / 3.00 | 2.3 % of rung 0 (best) | 1.3 % |
| 1i | iperf3 TCP, `-N`, one stream (separate evidence; whole run, no warm-up) | 0.699 M | 0.04 | 1.00 / 0.89 |  | 0.2 % |
| 1i | iperf3 SCTP, `-w 4M` (the raw program's window), one stream (separate evidence; whole run, no warm-up) | 1.63 M | 0.10 | 0.99 / 0.58 |  | 0.5 % |
| 1i | iperf3 SCTP, iperf3's own defaults, one stream (separate evidence; whole run, no warm-up) | 411 | 0.00 | 0.00 / 0.00 |  | 0.0 % |
| 1i | iperf2 TCP, one stream (separate evidence; whole run, no warm-up) | 0.762 M | 0.05 | 1.00 / 0.73 |  | 0.2 % |
| 1i | iperf2 UDP, one stream (separate evidence; whole run, no warm-up) | 0.607 M | 0.04 | 0.60 / 0.38 |  | 0.2 % |

## 4096 B

Model ceiling at 4096 B: **5.47 M** datagrams/s (22.40 GB/s) at 4 bytes per payload byte; 3.65 M at 6.

| Rung | What | Rate /s | GB/s | CPU (cores, sender / receiver) | Of the rung above | Of the model |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | memory, one copy by one thread (pool 256 MiB per side) | 3.12 M | 12.79 | 1.00 |  | 29..43 % of the bus peak as traffic (2 to 3 bytes a byte copied), 37 % of the best copy of this size (8 threads) |
| 0 | memory, 7 threads copying, two copies per datagram | 4.28 M | 17.53 | 7.00 |  | 78 % |
| 0 | cache, one copy by one thread (pool 128 KiB per side) | 16.39 M | 67.12 | 1.00 |  | none of it on the bus (the data stays in cache); 2.0 times the best copy of this size through memory (8 threads) |
| 1a | raw_mmsg, 1 sender + 1 receiver thread | 1.04 M | 4.25 | 1.00 / 0.68 | 33 % of rung 0 | 19 % |
| 1a | raw_mmsg, UDP_SEGMENT: 8 datagrams a message, cut by the kernel (1 + 1 threads) | 1.77 M | 7.24 | 1.00 / 0.68 | 57 % of rung 0 | 32 % |
| 1a | raw_mmsg, UDP_SEGMENT and UDP_GRO: cut by the sender's kernel, coalesced at the receiver's (1 + 1 threads) | 3.22 M | 13.17 | 1.00 / 0.68 | 103 % of rung 0 | 59 % |
| 1a | raw_mmsg, best of the grid: 4 senders + 2 receivers | 3.08 M | 12.63 | 4.00 / 2.00 | 72 % of rung 0 (best) | 56 % |
| 1b | raw_tcp, 1 sender + 1 receiver thread | 3.53 M | 14.47 | 1.00 / 0.71 | 113 % of rung 0 | 65 % |
| 1b | raw_tcp, best of the grid: 3 senders + 3 receivers | 9.94 M | 40.72 | 3.00 / 3.00 | 232 % of rung 0 (best) | 182 % |
| 1s | raw_sctp, 1 sender + 1 receiver thread | 1.03 M | 4.22 | 1.00 / 0.57 | 33 % of rung 0 | 19 % |
| 1s | raw_sctp, best of the grid: 3 senders + 3 receivers | 2.50 M | 10.25 | 2.99 / 3.00 | 58 % of rung 0 (best) | 46 % |
| 1i | iperf3 TCP, `-N`, one stream (separate evidence; whole run, no warm-up) | 0.646 M | 2.64 | 1.00 / 0.93 |  | 12 % |
| 1i | iperf3 SCTP, `-w 4M` (the raw program's window), one stream (separate evidence; whole run, no warm-up) | 0.943 M | 3.86 | 1.00 / 0.56 |  | 17 % |
| 1i | iperf3 SCTP, iperf3's own defaults, one stream (separate evidence; whole run, no warm-up) | 0.017 M | 0.07 | 0.00 / 0.00 |  | 0.3 % |
| 1i | iperf2 TCP, one stream (separate evidence; whole run, no warm-up) | 0.657 M | 2.69 | 1.00 / 0.76 |  | 12 % |
| 1i | iperf2 UDP, one stream (separate evidence; whole run, no warm-up) | 0.607 M | 2.49 | 0.75 / 0.53 |  | 11 % |
