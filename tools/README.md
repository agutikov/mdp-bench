# tools: building, measuring, generating

Everything that builds, runs and reads measurements. Each folder has an inventory of its own, except pure data.

| Entry | What it is |
| --- | --- |
| `bench/` | the sweep runner, the suite, the quick set, the ladder, the baseline and raw programs |
| `collect/` | what is recorded about a run beside the programs' own summaries: process, threads, kernel counters, environment |
| `env/` | network and CPU conditions for the host's owner to set up and check |
| `profile/` | profile jobs, flame graphs and the readers of a profile |
| `results/` | the generators of the pages of `results/0.0.1/` and of the library's `docs/performance.md` |
| `invariance/` | does a build still deliver what another build delivers |
| `compare_original/` | the pinned comparison of the original implementation with this tree |
| `microbench/` | microbenchmarks of one structure or operation each, on recorded inputs |
| `bench_checksum/` | the cost of datagram checksums |
| `bench_timing/` | the cost of the library's timing code |
| `mdp_calls/` | the program that drives the library through its public calls only |
| `raw_mdp/` | the program that runs the protocol's wire format and windows without the rest of the library |
| `probe_buffer_layout/` | probes of which buffer layouts the kernel accepts for direct I/O and UDP offloads |
| `builds.toml` | the earlier builds of the library and of this repository that something builds again, by commit |
| `builds.py` | builds of the library and its peer side by side from clean clones of given revisions |
| `unoptimized-consume-only.patch` | the change that gives the peer of the unoptimized build `--consume-only` (used by `builds.toml`) |
| `bench_build.sh` | the benchmark build (release by default) of the library and of this tree |
| `mdp_build.sh` | builds the library alone for benchmarks |
| `build_original.sh` | builds the build `original` of `builds.toml` and prints its peer's path |
| `alloc_build.sh` | builds the counting `operator new` that profile jobs preload |
| `mdp_tree.py` | where the library's source tree and build folder are |
| `mdp.json.in` | the template in which a build folder records them |
| `run_record.py` | puts the files of a run into the run record, `run.json` and `series.csv` |
| `validate_run.py` | checks a run record against its schema |
| `verify_run.py` | the verdicts of a run from the documents of its peers: may its numbers be believed |
| `metrics_table.py` | prints the metrics of a run by catalogue page |
| `metric_pages.py` | where the metric catalogue defines a name |
| `previous_layout.py` | reads the output of a build that wrote the layout before the current one |
| `udp_shim.py` | a UDP forwarder with seeded loss, for loopback tests without root |
| `report_pair.sh` | runs two peers on loopback and prints their summaries |
| `report_original_contrast.sh` | the original build directly and through the loss shim |
| `overhead_timing.py` | what the library's histograms and trace cost on a loopback scenario |
| `baseline_builds.py` | generator: the builds the committed baseline numbers were taken on |
| `gen_baseline_stats.py` | generator: the statistics fields the baseline programs write |
| `gen_peer_schema.py` | generator: the description of the peer's summary |
| `gen_run_schema.py` | generator: the schema and field tables of the run record |
| `gen_metrics_index.py` | generator: the index of the metric catalogue |
| `gen_verdict_docs.py` | generator: the description of the run verdicts |
| `generators.list` | the generator commands that are run with `--check` |
| `check_generators.sh` | runs every command of `generators.list` with `--check` |
| `check_baselines.sh` | fails when a baseline or raw program depends on the library |
| `requirements.txt` | the version of the plot renderer, exact because pictures are compared byte for byte |
