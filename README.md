# mdp-bench

Benchmarks of MDP, the message delivery protocol over UDP
([mdp](https://github.com/agutikov/mdp)), and of what it is compared with:

- `mdp_peer` (`src/peer/`): the load generator, receiver and verifier built on the library's public API;
- the baselines (`tools/bench/udp_mmsg.cc`, `tcp_framed.cc`, `sctp_msg.cc`, iperf2 through `tools/bench/iperf.py`; [docs/baselines.md](docs/baselines.md));
- the harness: sweeps, runner, collectors, controlled network and CPU conditions, validation of the harness itself;
- the analysis: reports, plots, noise bound, scaling and recovery readings, profiles with flame graphs;
- the benchmark suite (`./run_benchmarks.sh`) and the results (`results/`: pages of measurements, no data);
- what judges a change of the library ([tools/bench/README.md](tools/bench/README.md), "Two builds"): builds side by side
  (`tools/builds.py`), one command that says whether two behave alike (`tools/invariance/equal.py`), the interleaved A/B
  take, and microbenchmarks of single structures (`tools/microbench/`).

## Build

The library is built on its own; this tree is told where that build is.

```
meson setup ../mdp/build ../mdp && ninja -C ../mdp/build
meson setup build -Dmdp_build=../mdp/build && ninja -C build     # a relative mdp_build is relative to this tree
meson test -C build --no-suite heavy
```

The allocator is the application's choice, here the build of this tree: `-Dallocator=jemalloc|tcmalloc|mimalloc` links the
named one (found by `pkg-config`; it must be installed) into `mdp_peer` and the other programs that run the library, where it
replaces `malloc` for the whole process; `system`, the default, is the C library's. The test `allocator` reads where the
dynamic loader sends `malloc` and `free` and fails when they are not that allocator's. A sanitizer build keeps `system`. How an
allocator keeps memory that one thread allocates and another frees differs between them: watch the resident size with many
peers.

Without `-Dmdp_build` an installed mdp is used (`dependency('mdp')`). The benchmark scripts build both trees themselves
(`tools/bench_build.sh`: the library in `build/mdp-release`, this tree in `build/bench-release`), taking the library's
sources from the mdp source tree.

## What is taken from mdp

| What | From | Used by |
| --- | --- | --- |
| `libmdp.so`, the public headers | the mdp build folder | `mdp_peer`, the tests; the baselines take the headers only and link none of it |
| the source tree (read from the build folder's record; `-Dmdp_source` overrides) | the checkout the build was configured from | the tests (shared test headers, `tests/oracle/`), `docs/stats-schema.json`, `include/mdp/stats.h`, `docs/config-keys.md` (generators and tests), one test that measures an internal structure, the microbenchmarks of internal functions (`tools/bench_timing`, `tools/bench_checksum`), the invariance command (`tests/oracle/`, shared test headers) |
| the git history | the same checkout | the commit a run records, the builds of earlier states (`tools/builds.toml`, `tools/build_original.sh`) |

One page of the library is held from here: its `docs/performance.md` summarises [results/0.0.1](results/0.0.1/README.md), and the
check of the generators (`tools/results/performance_check.py`) fails when a figure of its tables is not one of that record.

A tool run by hand finds the library the same way (`tools/mdp_tree.py`): the build folder it is given, `MDP_SOURCE` and
`MDP_BUILD`, `build/` here, a checkout named `mdp` beside this one. A sanitizer or mutation build (`-Db_sanitize`,
`-Dmutations=true`) needs an mdp build configured the same way.

## Dependencies

C++23, Meson and Ninja, spdlog, Glaze, CLI11; Python 3.11 or later; matplotlib at the version of
`tools/requirements.txt` for the plots. Optional, each reported as unavailable when absent: `perf`, iperf2, `shellcheck`.
Optional, only for `-Dallocator=`: jemalloc, tcmalloc (`libtcmalloc_minimal`), mimalloc.

## Documentation

The measurements of version 0.0.1 of the library are in [results/0.0.1](results/0.0.1/README.md), those of the other transports and
of the host beside it ([results/](results/README.md); orientation only: one host, the loopback; the full suite was not run). What a measurement has to be to count is [docs/specification.md](docs/specification.md).
[docs/README.md](docs/README.md) lists the pages; [tools/bench/README.md](tools/bench/README.md) is the guide from
nothing to a table and describes the suite. Generated files carry their generator's name; `tools/check_generators.sh`
runs every generator of `tools/generators.list` with `--check`.

Nothing here needs root. What does (network namespaces, netem, offloads, sysctls, the governor) is a script of
`tools/env/` that the owner of the host runs ([tools/env/README.md](tools/env/README.md)).

## License

LGPL-3.0-or-later, see [LICENSE](LICENSE).
