# iperf2 and iperf3 against the raw programs

A record of one take, not regenerated: take it again with the command it names. **Orientation only**: one laptop (i9-14900HX, Linux 7.3), the loopback, windows of seconds. Take it again: `tools/bench/ladder.py take`.

iperf2 (`iperf -c ... -l SIZE -P 1`, TCP with `-N`, UDP with `-u -b 100G`) and iperf3 (`iperf3 -c ... -l SIZE -P 1 -J`, TCP with `-N`, or `--sctp`), each with a server of its own on the first receiver core and the client on the first sender core. They are separate evidence: outside the chain of fractions and held to no verdict of the suite (wire rate, no fill, no check). Each does one `write` or `send` per message, so the comparable raw cell is the raw program with `--batch 1` (the better of its spinning and its blocking receiver, which is how iperf receives). If an iperf beat its raw program, the raw program would be suboptimal or wrong.

| Size | iperf2 UDP /s | `raw_mmsg --batch 1` /s | iperf2 UDP over it | iperf2 TCP /s (median of 3) | iperf3 TCP /s (median of 3) | `raw_tcp --batch 1` /s | `raw_tcp --batch 1 --rcvlowat 64KiB` /s | iperf2 over the better | iperf3 over the better | iperf3 SCTP `-w 4M` /s | `raw_sctp --batch 1` /s | iperf3 over it | iperf3 SCTP defaults /s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 64 B | 0.607 M | 1.14 M | 53 % | 0.762 M | 0.699 M | 0.704 M | 0.919 M | 83 % | 76 % | 1.63 M | 1.69 M | 96 % | 411 |
| 1024 B | 0.607 M | 1.13 M | 54 % | 0.705 M | 0.682 M | 0.680 M | 0.761 M | 93 % | 90 % | 1.44 M | 1.40 M | 103 % | 245 |
| 4096 B | 0.607 M | 0.962 M | 63 % | 0.657 M | 0.646 M | 0.665 M | 0.667 M | 98 % | 97 % | 0.943 M | 0.925 M | 102 % | 0.017 M |

The three runs of each TCP cell (received messages a second; a loopback TCP run of one write per message has two modes at 4 KiB):

* 64 B: iperf2 TCP 0.761 M / 0.762 M / 0.768 M; iperf3 TCP 0.695 M / 0.699 M / 0.701 M
* 1024 B: iperf2 TCP 0.669 M / 0.705 M / 0.710 M; iperf3 TCP 0.678 M / 0.682 M / 0.685 M
* 4096 B: iperf2 TCP 0.629 M / 0.657 M / 0.661 M; iperf3 TCP 0.643 M / 0.646 M / 0.648 M

An iperf above its raw program at the same settings in 2 cells, **each within the threshold of the raw program against itself** (twice the largest spread of six rounds), so not told from noise: iperf3 SCTP at 1024 B (1.44 M over 1.40 M, +2.6 %, the raw program's threshold 20.7 %: within it); iperf3 SCTP at 4096 B (0.943 M over 0.925 M, +2.0 %, the raw program's threshold 10.9 %: within it).
