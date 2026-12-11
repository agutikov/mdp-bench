# Specification of the benchmarks

What a measurement here has to be to count, what is compared with what, and what the measurements cannot see. The details are in
the pages this one links; the numbers are under [`results/`](../results/0.0.1/README.md).

## The question

How fast does MDP move messages, request and answer first, on a given host, against what the kernel gives without it, and what does
it cost.

- **Throughput first**: messages, requests or payload bytes a second. CPU, memory and latency are measured and reported; a change
  that buys rate with them is accepted.
- **The answer is never traded**: which messages arrive, their bytes, delivery once, and an outcome for every message. A
  configuration changes speed and resources only. This is checked by the verdicts of a run and by comparing builds
  (`tools/invariance/equal.py`, [the bench guide](../tools/bench/README.md), "Invariance"), not by a rate.
- **No clock decides a test.** The tests hold the tools to constructed and recorded inputs; a measurement is run by hand.

## What counts as goodput

A rate is **goodput** only when the receiving application got the messages, their payloads verified, each once, and the run drained to
its end after the generator stopped. Anything weaker is a **wire rate** and is labelled so. The rules are written once, as the
verdicts of a run: [metrics/13-verdicts.md](metrics/13-verdicts.md), [metrics/02-goodput.md](metrics/02-goodput.md).

## The primary workload

**4 KiB request/response with many requests open** (random block I/O): `mdp_peer --pattern reqresp --size 4KiB --outstanding N`,
every request answered; `--answer-size` gives the read form (small request) and the write form (small answer).

| What | In force |
| --- | --- |
| Network forms, each a result set of its own | MTU 9000 with 4 KiB blocks (a request is one datagram); MTU 1500 with 1 KiB blocks (four blocks, one confirmation bitmap). Over the loopback both are labelled loopback-only |
| Headline metrics | requests a second; round trip p50, p99, p99.9; CPU a request at both ends; retransmitted share; socket drops |
| Conditions, in this order | no loss; loss of 0.1, 1 and 5 %; many clients to one server; one large transfer (64 and 256 MiB) beside the requests; recovery after a burst of loss |
| Comparison | framed TCP with the same number of requests open, one connection a pair |
| Secondary | one way: small messages (`iops`) and large ones (`bulk`); 1 KiB messages in 1 KiB blocks, the library's default block |

## Builds

- Every build a tool compares against is recorded by commit in [`tools/builds.toml`](../tools/builds.toml), the one place that names
  them. `tools/builds.py make` builds any pair of commits of `mdp` and this repository side by side.
- Benchmarks are release builds from `tools/bench_build.sh` (`-O3`; no link-time optimization, no `-march=native`), so that
  neither the library nor a comparison program has a flag the other has not.
- The sweep variant `unoptimized` is **the tree as it stands**, not an unoptimized build: the name is the one the committed tables
  carry. The build before the data path was optimized is `unoptimized` of `tools/builds.toml`.
- The allocator is the system's; another one is the application's choice and the build option `allocator` here, never a
  dependency of the library.
- A build under test records the commits it was made from; a directory of a suite run refuses to mix two.

## The environment

- Mains power, platform profile and governor `performance`, nothing else heavy running. A run taken otherwise is labelled
  orientation only; one beside a busy neighbour is flagged and left out.
- Processes pinned, one hardware thread a core; CPU 0, where interrupts land, is used last.
- Socket buffers are read back and what the kernel gave is recorded: hosts cap them (`net.core.rmem_max`, `wmem_max`).
- Anything that needs root (governor, namespaces, `netem`, offloads, sysctls, `perf` in the kernel) is printed as a command for the
  host's owner, never run: [tools/env/README.md](../tools/env/README.md). A row whose environment is not confirmed is not run and
  says so.
- No benchmark reads or writes a drive; files of example programs are on a tmpfs.

## Methods

| Method | For | Where |
| --- | --- | --- |
| The suite (`./run_benchmarks.sh all`) | **results**: every sweep with repeats, a noise bound from repeated takes, a drift guard at both ends, profiles, a generated report | [tools/bench/README.md](../tools/bench/README.md) |
| The quick set (`./run_benchmarks.sh quick A B`) | judging a change: a dozen short points, two builds interleaved | [quick-set.md](quick-set.md) |
| Several builds in one take (`tools/bench/chain.py`) | a line of builds, or one build with each setting switched | [the bench guide](../tools/bench/README.md) |
| The ladder (`tools/bench/ladder.py`) | what each layer costs, from a copy in memory to the library; the competitors | [raw-programs.md](raw-programs.md), [results](../results/0.0.1/ladder.md) |
| Profiles (`tools/profile/profile.py`) | which thread is busy and where | `tools/profile/` |

**Repeats and noise.** The suite takes three to five repeats a point and judges "within noise" by the bound of the point's class,
derived from three takes of the same points ([`results/noise.json`](../results/noise.json)).

**Judging a change by the quick set.** Rounds alternate which build runs first. A metric moved when its medians differ by more than
the point's threshold ([`tools/bench/quick_thresholds.toml`](../tools/bench/quick_thresholds.toml): twice the largest spread of a
build against itself, never below the class's noise bound); for the pages of [results/0.0.1](../results/0.0.1/optimizations.md) every
round must also have moved the same way. A change is kept when it raises a rate beyond its threshold and lowers no rate of a
throughput point beyond its own. A change judged to have a worse result at one point is retaken before it is believed. Every
quick-set number is orientation only.

## Comparison programs and their fairness

`tcp_framed`, `udp_mmsg`, `sctp_msg`: [baselines.md](baselines.md) says what each promises and does not.

- They speak the payload of `mdp_peer` (same header, fill, checksum, verdicts), and link nothing of the library.
- They are tuned by the method used on the library: one technique at a time, against its base, on interleaved rounds. A comparison
  with an untuned competitor is not made.
- Both forms are shown: the application neither writes nor reads the payload (the transport's own cost), and writes and checks it.
- What differs is written beside the numbers: a program without reliability is a wire rate with its loss; one with one thread a side
  uses fewer CPUs than the library, which has an engine thread beside the application's.

## Blind spots

- One host, the loopback: no real MTU, adapter, offload, round trip, congestion or loss that is not injected. The sweeps over network
  namespaces and `netem` need root and have not been run.
- The full suite has not been run on version 0.0.1. The sweeps committed under `results/` are of a much earlier build.
- `perf` sees user space only unless `kernel.perf_event_paranoid` is lowered: the kernel's share is a thread's system time.
- With receive coalescing and send segmentation the kernel's datagram and drop counters count a joined message once
  ([metrics/10-kernel.md](metrics/10-kernel.md)).
- A window of seconds can end while queues are still filling: `bounded_memory` then fails in some runs of an unchanged build. The
  long form of the point (`tools/bench/quick_peers_long.toml`) tells that from memory that keeps growing.
- `peers-16`, `mixed`, `oneway-4k-consume` and the 1 MiB points spread widely: a change of a third may not show.
- The quick set runs with both statistics histograms on, which are off by default and cost rate at small messages.
- The peer's payload fill and software checksum are most of the CPU of a verified run: at small and at large messages the writing
  peer, not the library, is often what bounds.
- A rate of large messages on one host depends on whether the kernel has free huge pages for the receive memory
  (`tools/profile/large_transfer.py` reads both).
- Loopback TCP with one write a message has two speeds far apart at 4 KiB; a threshold for it needs enough rounds to hold both.
- SCTP over the loopback with the kernel's default buffers stalls for the retransmission timer; `sctp_msg` asks for large ones.

## Known issues

[`tools/bench/issues.toml`](../tools/bench/issues.toml) is the register of the open defects of the library, of the benchmark programs
and of the tests, and of the closed ones a committed run was marked with. A sweep, run or report names an issue by its id there.
