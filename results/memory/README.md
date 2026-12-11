# What the memory of the host gives a copy

What the host's memory gives to a copy, by one thread and by all of them, so that the row 1 of [the ladder](../0.0.1/comparison.md#the-ladder-at-1-kib-from-a-copy-in-memory-to-the-library) (one copy of 1 KiB by one thread) is read against what the memory can do and not against the model of a datagram's path. **Orientation only.** Taken by `tools/bench/ladder.py take --rungs m` (the cells and their placement: `tools/bench/ladder_memory.py`); one cell by hand: `raw_mem copy --size 1024 --pool 256MiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s`.

Conditions: `raw_mem copy`, a block walked through each thread's own source and destination pool in order, the pools touched once before the window; **pools of 256MiB each, a thread, for 1 to 16 threads and 128MiB for 24 and 32** (far beyond the 36 MiB of L3); 2 s window after 0.5 s warm-up; 3 rounds of all 92 cells, the second round in the reverse order, 2 s of rest between two cells (three times that after 16 threads or more); the figure is the median of the rounds with the least and the most. Threads: 1: 1 performance core; 2: 2 performance cores; 4: 4 performance cores; 8: 8 performance cores (all of them); 16: 8 performance + 8 efficiency cores; 24: every physical core: 8 performance + 16 efficiency; 32: every hardware thread: the siblings of the performance cores too. Host at the start: mains power online, platform profile performance, governor performance x7. Transparent huge pages `[always] madvise never`, `defrag` `always defer defer+madvise [madvise] never`; caches L1d 896 KiB (24 instances), L2 32 MiB (12 instances), L3 36 MiB (1 instance); peak of the bus 89.6 GB/s (`tools/results/memory_bound.py`). The package temperature read just after a run was 82 degrees at the median and 100 at the most (the rounds of a cell differ by 8.0 % at the most, so no cell shows a throttled round); the busiest share of a cell's CPUs that something else kept busy just before it was 10 %; 0 runs were discarded for mains power.

**The result.** The most any cell copied is **34.2 GB/s** (`raw_mem copy --size 4096 --pool 256MiB --threads 8`): 8.3 M copies a second of 4 KiB, or 76..114 % of the 89.6 GB/s peak as bus traffic (114 % with write-allocate). A pass that only reads got 82.1 GB/s (92 % of the peak) and one that only writes 43.8 GB/s. **One thread copies 1 KiB at 12.8 GB/s, 12.53 M copies a second**, and 4 KiB, 64 KiB and 1 MiB blocks at 12.7..12.9 GB/s; **all 32 hardware threads together copy 1 KiB at 26.1 GB/s, 25.45 M copies a second**. One core gets 38 % of the most the memory copied. From 8 threads up the copy of 1 KiB does not rise: 29.7 GB/s with 8, 27.3 with 16, 26.3 with 24 and 26.1 with 32.

**The most the memory gave a copy, and where the one thread and the row 1 stand.** The bus carries 2 bytes for each byte copied (it is read, it is written) and 3 when the store reads its line first (write-allocate); the two are the ends of each range. **Of the peak**: over 89.6 GB/s. **Of the read limit**: over the most that a pass that only reads got (82.1 GB/s, `raw_mem read --size 1048576 --pool 128MiB --threads 24 --cpus 2,4,6,8,10,12,14,0,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31 --duration 2s --warmup 0.5s`). A range that passes 100 % says that its upper end does not apply: the best copy cannot be moving 3 bytes a byte over this bus, so it does not read the destination lines first.

| What | Copies a second | GB/s copied | Bus GB/s: x2 / x3 | Of the peak: x2..x3 | Of the read limit: x2..x3 | Command |
| --- | --- | --- | --- | --- | --- | --- |
| the most any block size and thread count gave: blocks of 4 KiB, 8 threads | 8.34 M (8.26..8.35) | 34.2 | 68.3 / 102.5 | 76..114 % | 83..125 % | `raw_mem copy --size 4096 --pool 256MiB --threads 8 --cpus 2,4,6,8,10,12,14,0 --duration 2s --warmup 0.5s` |
| one thread, 1 KiB (the library's granularity): blocks of 1 KiB, 1 thread | 12.53 M (12.41..12.58) | 12.8 | 25.7 / 38.5 | 29..43 % | 31..47 % | `raw_mem copy --size 1024 --pool 256MiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s` |
| the row 1 of the ladder: one thread, 1 KiB, 256 MiB (the levels' take) | 13.38 M (13.31..13.49) | 13.7 | 27.4 / 41.1 | 31..46 % | 33..50 % | `raw_mem copy --size 1024 --pool 256MiB` (`tools/bench/ladder.py take --rungs k --only mem`) |
| one thread, 1 MiB: blocks of 1 MiB, 1 thread | 12.2 k (12.0..12.3) | 12.7 | 25.5 / 38.2 | 28..43 % | 31..47 % | `raw_mem copy --size 1048576 --pool 256MiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s` |
| all 8 performance cores, 1 KiB: blocks of 1 KiB, 8 threads | 29.01 M (28.86..29.20) | 29.7 | 59.4 / 89.1 | 66..99 % | 72..108 % | `raw_mem copy --size 1024 --pool 256MiB --threads 8 --cpus 2,4,6,8,10,12,14,0 --duration 2s --warmup 0.5s` |
| all 24 physical cores, 1 KiB: blocks of 1 KiB, 24 threads | 25.69 M (25.60..25.73) | 26.3 | 52.6 / 78.9 | 59..88 % | 64..96 % | `raw_mem copy --size 1024 --pool 128MiB --threads 24 --cpus 2,4,6,8,10,12,14,0,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31 --duration 2s --warmup 0.5s` |
| all 32 hardware threads, 1 KiB: blocks of 1 KiB, 32 threads | 25.45 M (25.43..25.58) | 26.1 | 52.1 / 78.2 | 58..87 % | 63..95 % | `raw_mem copy --size 1024 --pool 128MiB --threads 32 --cpus 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31 --duration 2s --warmup 0.5s` |

**Bytes copied a second, GB/s** (median, least..most of the rounds; the most of the table in bold):

| Threads | 64 B | 1 KiB | 4 KiB | 64 KiB | 1 MiB |
| --- | --- | --- | --- | --- | --- |
| 1 | 11.5 (11.5..11.6) | 12.8 (12.7..12.9) | 12.9 (12.8..12.9) | 12.8 (12.4..12.9) | 12.7 (12.6..12.9) |
| 2 | 17.5 (17.4..17.6) | 18.3 (18.2..18.3) | 18.1 (18.0..18.1) | 18.6 (18.6..18.6) | 18.8 (18.7..18.8) |
| 4 | 21.9 (21.8..21.9) | 24.9 (24.8..24.9) | 31.5 (31.5..31.6) | 29.8 (29.3..29.8) | 29.5 (29.5..29.5) |
| 8 | 25.3 (25.2..25.4) | 29.7 (29.6..29.9) | **34.2 (33.8..34.2)** | 33.9 (33.3..34.2) | 34.1 (34.0..34.2) |
| 16 | 24.8 (24.6..24.9) | 27.3 (27.3..27.5) | 30.5 (30.4..30.9) | 30.3 (30.3..30.5) | 30.3 (30.2..30.7) |
| 24 | 24.6 (24.5..24.9) | 26.3 (26.2..26.3) | 28.8 (28.5..29.0) | 28.7 (28.5..28.9) | 28.7 (28.7..28.7) |
| 32 | 25.0 (25.0..25.4) | 26.1 (26.0..26.2) | 28.9 (28.9..29.0) | 28.7 (28.5..28.9) | 28.5 (28.2..28.6) |

**Copies a second** (median):

| Threads | 64 B | 1 KiB | 4 KiB | 64 KiB | 1 MiB |
| --- | --- | --- | --- | --- | --- |
| 1 | 180 M | 12.53 M | 3.15 M | 0.20 M | 0.01 M |
| 2 | 273 M | 17.85 M | 4.41 M | 0.28 M | 0.02 M |
| 4 | 342 M | 24.28 M | 7.69 M | 0.45 M | 0.03 M |
| 8 | 395 M | 29.01 M | 8.34 M | 0.52 M | 0.03 M |
| 16 | 387 M | 26.70 M | 7.45 M | 0.46 M | 0.03 M |
| 24 | 385 M | 25.69 M | 7.03 M | 0.44 M | 0.03 M |
| 32 | 390 M | 25.45 M | 7.07 M | 0.44 M | 0.03 M |

Re-take: `tools/bench/ladder.py take --rungs m`; one cell: its command in the tables above.

**What one core gets, and how that falls as cores are added** (1 KiB blocks; the efficiency cores and the second hardware threads are slower cores or half a core, so the per-thread figure falls with them as well as with the bus). **Of the read limit**: the copy's bus traffic over the most a pass that only reads got; the last column is such a pass at 1 KiB:

| Threads | GB/s copied | A thread's share, GB/s | Bus GB/s: x2 / x3 | Of the read limit: x2..x3 | A pass that only reads, GB/s |
| --- | --- | --- | --- | --- | --- |
| 1 | 12.8 (12.7..12.9) | 12.8 | 25.7 / 38.5 | 31..47 % | 23.5 (22.9..24.8) |
| 2 | 18.3 (18.2..18.3) | 9.1 | 36.6 / 54.8 | 45..67 % | 43.9 (43.8..44.0) |
| 4 | 24.9 (24.8..24.9) | 6.2 | 49.7 / 74.6 | 61..91 % | 62.5 (61.9..63.5) |
| 8 | 29.7 (29.6..29.9) | 3.7 | 59.4 / 89.1 | 72..108 % | 79.4 (78.8..79.8) |
| 16 | 27.3 (27.3..27.5) | 1.7 | 54.7 / 82.0 | 67..100 % | 79.8 (78.8..80.0) |
| 24 | 26.3 (26.2..26.3) | 1.1 | 52.6 / 78.9 | 64..96 % | 80.8 (80.7..81.4) |
| 32 | 26.1 (26.0..26.2) | 0.8 | 52.1 / 78.2 | 63..95 % | 80.3 (80.1..81.2) |

**In cache: 1 KiB blocks in pools of 128 KiB** (source and destination, a thread: inside the L2 of a core; the 24 and 32 threads include the efficiency cores, which share an L2 four to a cluster):

| Threads | Copies a second | GB/s copied | Through memory, GB/s | Times | Command |
| --- | --- | --- | --- | --- | --- |
| 1 | 56.79 M (56.22..57.01) | 58.2 (57.6..58.4) | 12.8 (12.7..12.9) | 4.5 | `raw_mem copy --size 1024 --pool 128KiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s` |
| 2 | 113.73 M (112.96..114.32) | 116.5 (115.7..117.1) | 18.3 (18.2..18.3) | 6.4 | `raw_mem copy --size 1024 --pool 128KiB --threads 2 --cpus 2,4 --duration 2s --warmup 0.5s` |
| 4 | 211.16 M (208.49..211.53) | 216.2 (213.5..216.6) | 24.9 (24.8..24.9) | 8.7 | `raw_mem copy --size 1024 --pool 128KiB --threads 4 --cpus 2,4,6,8 --duration 2s --warmup 0.5s` |
| 8 | 401.17 M (398.00..402.14) | 410.8 (407.5..411.8) | 29.7 (29.6..29.9) | 13.8 | `raw_mem copy --size 1024 --pool 128KiB --threads 8 --cpus 2,4,6,8,10,12,14,0 --duration 2s --warmup 0.5s` |
| 16 | 444.13 M (442.41..446.49) | 454.8 (453.0..457.2) | 27.3 (27.3..27.5) | 16.6 | `raw_mem copy --size 1024 --pool 128KiB --threads 16 --cpus 2,4,6,8,10,12,14,0,16,17,18,19,20,21,22,23 --duration 2s --warmup 0.5s` |
| 24 | 458.08 M (453.63..462.38) | 469.1 (464.5..473.5) | 26.3 (26.2..26.3) | 17.8 | `raw_mem copy --size 1024 --pool 128KiB --threads 24 --cpus 2,4,6,8,10,12,14,0,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31 --duration 2s --warmup 0.5s` |
| 32 | 515.79 M (509.66..520.34) | 528.2 (521.9..532.8) | 26.1 (26.0..26.2) | 20.3 | `raw_mem copy --size 1024 --pool 128KiB --threads 32 --cpus 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31 --duration 2s --warmup 0.5s` |

**A pass that only reads, and one that only writes** (`raw_mem read` sums 64-bit words, `raw_mem write` is `memset`; GB/s of bytes read or written, so a write that reads its line first moves twice that on the bus; the last column stores around the cache, so it does not):

| Threads | read, 1 KiB blocks | read, 1 MiB | write, 1 KiB | write, 1 MiB | write around the cache, 1 MiB |
| --- | --- | --- | --- | --- | --- |
| 1 | 23.5 (22.9..24.8) | 25.0 (24.3..25.0) | 17.0 (16.4..17.0) | 18.3 (18.1..18.3) | 49.5 (48.3..49.5) |
| 2 | 43.9 (43.8..44.0) | 45.9 (45.2..45.9) | 26.8 (26.5..26.8) | 27.6 (27.4..27.6) | - |
| 4 | 62.5 (61.9..63.5) | 63.1 (61.7..63.2) | 42.5 (42.3..42.5) | 43.8 (43.6..43.9) | - |
| 8 | 79.4 (78.8..79.8) | 80.4 (80.0..80.7) | 41.2 (41.1..41.4) | 43.5 (43.5..43.8) | 64.4 (64.3..66.6) |
| 16 | 79.8 (78.8..80.0) | 80.4 (79.6..80.4) | 37.9 (37.4..38.1) | 41.6 (41.3..42.0) | - |
| 24 | 80.8 (80.7..81.4) | 82.1 (80.8..82.1) | 37.6 (37.3..37.9) | 40.7 (40.0..40.8) | - |
| 32 | 80.3 (80.1..81.2) | 79.7 (79.2..80.4) | 38.0 (38.0..38.6) | 40.3 (40.0..40.5) | 63.3 (62.8..66.2) |

The same in cache (128 KiB pools, 1 KiB blocks): read, 1 thread: 53.8 (51.7..54.2) GB/s; read, 32 threads: 671.2 (658.5..687.4) GB/s; write, 1 thread: 81.5 (80.4..83.1) GB/s; write, 32 threads: 653.9 (652.3..662.1) GB/s.

**What limits one thread at 1 KiB: the same copy, one change at a time** (one thread on CPU 2):

| What changes | Copies a second | GB/s | Against the first row | Command |
| --- | --- | --- | --- | --- |
| `memcpy`, blocks in order, pools of 256 MiB (the cell the others are read against) | 12.53 M (12.41..12.58) | 12.8 (12.7..12.9) | - | `raw_mem copy --size 1024 --pool 256MiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s` |
| blocks in a fixed random order (the prefetcher does not see the next block) | 7.63 M (7.27..7.64) | 7.8 (7.4..7.8) | -39 % | `raw_mem copy --size 1024 --pool 256MiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s --access random` |
| the lines of the block 2 ahead fetched by software | 13.58 M (13.41..13.61) | 13.9 (13.7..13.9) | +8 % | `raw_mem copy --size 1024 --pool 256MiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s --ahead 2` |
| the lines of the block 8 ahead fetched by software | 13.36 M (12.92..13.37) | 13.7 (13.2..13.7) | +7 % | `raw_mem copy --size 1024 --pool 256MiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s --ahead 8` |
| the lines of the block 32 ahead fetched by software | 12.42 M (12.17..12.42) | 12.7 (12.5..12.7) | -1 % | `raw_mem copy --size 1024 --pool 256MiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s --ahead 32` |
| `rep movsb` | 10.06 M (9.81..10.07) | 10.3 (10.0..10.3) | -20 % | `raw_mem copy --size 1024 --pool 256MiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s --impl movsb` |
| a loop of 32-byte vector moves | 11.65 M (11.52..11.72) | 11.9 (11.8..12.0) | -7 % | `raw_mem copy --size 1024 --pool 256MiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s --impl avx2` |
| stores around the cache (16-byte non-temporal), no read of the destination line | 16.10 M (15.94..16.45) | 16.5 (16.3..16.8) | +29 % | `raw_mem copy --size 1024 --pool 256MiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s --nt` |
| pools in transparent huge pages (512 of 512 MiB were) | 12.46 M (12.37..12.55) | 12.8 (12.7..12.9) | -1 % | `raw_mem copy --size 1024 --pool 256MiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s --huge` |
| pools of 8 MiB: 16 MiB in the L3 | 29.04 M (28.29..29.28) | 29.7 (29.0..30.0) | +132 % | `raw_mem copy --size 1024 --pool 8MiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s` |
| pools of 128 KiB: in the L2 | 56.79 M (56.22..57.01) | 58.2 (57.6..58.4) | +353 % | `raw_mem copy --size 1024 --pool 128KiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s` |
| 1 MiB blocks (one `memcpy` of 1 MiB) | 12.2 k (12.0..12.3) | 12.7 (12.6..12.9) | -1 % | `raw_mem copy --size 1048576 --pool 256MiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s` |
| 64 B blocks | 180.19 M (180.10..181.55) | 11.5 (11.5..11.6) | -10 % | `raw_mem copy --size 64 --pool 256MiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s` |
| only reading (a pass, GB/s read) | 22.91 M (22.35..24.19) | 23.5 (22.9..24.8) | +83 % | `raw_mem read --size 1024 --pool 256MiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s` |
| only writing (`memset`, GB/s written) | 16.57 M (16.00..16.59) | 17.0 (16.4..17.0) | +32 % | `raw_mem write --size 1024 --pool 256MiB --threads 1 --cpus 2 --duration 2s --warmup 0.5s` |

**The same with 8 and with 32 threads** (GB/s copied):

| What changes | 1 thread | 8 threads | 32 threads |
| --- | --- | --- | --- |
| `memcpy` (as in the table above) | 12.8 (12.7..12.9) | 29.7 (29.6..29.9) | 26.1 (26.0..26.2) |
| stores around the cache | 16.5 (16.3..16.8) | 35.8 (35.6..36.0) | 36.0 (35.7..36.2) |
| pools in huge pages | 12.8 (12.7..12.9) | 29.8 (29.5..29.8) | 26.1 (26.1..26.2) |
| the block 8 ahead fetched | 13.7 (13.2..13.7) | 22.9 (22.8..23.0) | 23.6 (23.4..23.6) |

**Reading.** *What limits one thread* is not the block (4 KiB to 1 MiB give the same rate as 1 KiB), not the translation of addresses (huge pages: -1 %), not the start of each block for the prefetcher (the lines of the next block fetched by software: +8 % for 2 blocks ahead, +7 % for 8, -1 % for 32), not the instructions (`rep movsb` -20 %, vector moves -7 %) and not the bus: one thread's copy puts 31..47 % of the read limit on it, while a pass that only reads gets 23.5 GB/s from one core and 62.5 GB/s from 4, and 8 cores copy 2.3 times what one does. Two things do move it: stores that skip the read of the destination line (+29 %: they move a third less over the bus), and what the data is in: a pool in the L3 gives 29.7 GB/s and one in the L2 58.2 GB/s, against 12.8 GB/s through memory; a random order of the blocks, which the prefetcher cannot follow, loses 39 %. What is left is how much a core keeps in flight to the memory at its latency. That is a conclusion by elimination: the latency and the number of lines in flight were not measured here.

**Of the model.** The ceiling of 21.88 M a second at 1 KiB in `tools/results/memory_bound.py` is for a datagram, which the kernel copies twice, at 4 bytes of bus traffic a byte of payload and all of the bus; the row 1 is **one** copy by **one** core. Read against it (61 %), it compares a core with the bus. The like comparison is the traffic of the copies against the peak: the row 1's 12.8 GB/s of copying is 29..43 % of the 89.6 GB/s peak, and 38 % of what all the cores together copied. The memory rows of [the raw tables](../raw/README.md) say it so.

**What 6 M messages a second of 1 KiB ask of the memory**, if every copy went to the memory (the kernel's packet buffers and the library's slots are reused and mostly stay in cache, so this is an upper bound; `tools/results/memory_bound.py` makes the same count). **The busiest thread** is the receiving one: the kernel's copy into the library's buffer, and the delivery copy where there is one; its GB/s of copies is read against one thread's copy through memory (12.8 GB/s) and in cache (58.2 GB/s), both of 1 KiB blocks in this take.

| Path | Copies a message | GB/s copied at 6 M | Bus GB/s: x2 / x3 | Of the peak: x2..x3 | Of the read limit: x2..x3 | Of the most the memory copied | Copies on the busiest thread: GB/s | Of one thread's copy through memory / in cache |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| the kernel's two copies (send, receive), the application reading nothing | 2 | 12.3 | 24.6 / 36.9 | 27..41 % | 30..45 % | 36 % | 1: 6.1 GB/s | 48 % / 11 % |
| the kernel's two copies and one delivery copy by the library | 3 | 18.4 | 36.9 / 55.3 | 41..62 % | 45..67 % | 54 % | 2: 12.3 GB/s | 96 % / 21 % |

The ceiling a model puts on message rates: [ceiling.md](ceiling.md).
