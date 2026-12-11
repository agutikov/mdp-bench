# Documentation

Pages marked *generated* are produced from the source by a generator whose `--check` the tests run
(`tools/check_generators.sh`); edit the generator, not the page. The library's own pages (protocol, API,
configuration keys, statistics) are in [mdp](https://github.com/agutikov/mdp/blob/master/docs/README.md).

| # | Page | For | Content |
| --- | --- | --- | --- |
| 1 | [peer.md](peer.md) | user of `mdp_peer` | roles, load, verification, draining, exit status, what the numbers mean |
| 2 | [peer-summary.md](peer-summary.md) | user of `mdp_peer` | fields of the summary (*generated* by `tools/gen_peer_schema.py`) |
| 3 | [peer-summary-schema.json](peer-summary-schema.json) | tools | schema of the summary (*generated*) |
| 4 | [run-record.md](run-record.md) | user of `mdp_peer` | the record of a run, `run.json` and `series.csv`: every field with its unit, the metric that defines it and whether it is valid on one host only (*generated* by `tools/gen_run_schema.py`) |
| 5 | [run-schema.json](run-schema.json) | tools | schema of the run record (*generated*); `tools/validate_run.py` checks a run against it |
| 6 | [metrics/README.md](metrics/README.md) | user of the library or of `mdp_peer` | the metric catalogue: every metric's definition, unit, source, cost and invariant check, one page per category (index *generated* by `tools/gen_metrics_index.py`) |
| 7 | [metrics/13-verdicts.md](metrics/13-verdicts.md) | user of `mdp_peer` | the seven run verdicts: what each checks, when a run is eligible for goodput claims; fields in [metrics/verdict-fields.md](metrics/verdict-fields.md) and [verdict-schema.json](verdict-schema.json) (*generated* by `tools/gen_verdict_docs.py`) |
| 8 | [../tools/bench/README.md](../tools/bench/README.md) | whoever measures | from nothing to a sweep's table; the benchmark suite |
| 9 | [quick-set.md](quick-set.md) | whoever measures | the quick set: eleven points of existing sweeps with short windows, one pass of one build or two builds interleaved, one command (`./run_benchmarks.sh quick`) |
| 10 | [raw-programs.md](raw-programs.md) | whoever measures | the raw programs of the ladder of raw limits (`raw_mem`, `raw_mmsg`, `raw_tcp`, `raw_sctp`), `raw_mdp` (the protocol alone) and `mdp_calls` (the library's calls): options, counters, worked examples, how to measure with them |
| 11 | [baselines.md](baselines.md) | whoever measures | the baselines `tcp_framed`, `udp_mmsg`, `sctp_msg`: what each gives and does not give, the flags, the techniques the defaults were judged on |
| 12 | [specification.md](specification.md) | whoever measures | what a measurement has to be to count: goodput, the primary workload, builds, environment, methods and thresholds, fairness of the comparisons, blind spots, known issues |
| 13 | [../results/0.0.1/README.md](../results/0.0.1/README.md) | whoever wants the numbers | the measurements of version 0.0.1: which build, under what conditions, what got worse (*generated* by `tools/results/headline.py`) |
| 14 | [../results/0.0.1/headline.md](../results/0.0.1/headline.md) | whoever wants the numbers | the quick set before and after the data path was optimized; reference lines, histograms, busy threads, memory (*generated*) |
| 15 | [../results/0.0.1/ladder.md](../results/0.0.1/ladder.md) | whoever wants the numbers | from a copy in memory to the library; the library against framed TCP, SCTP and raw UDP (*generated* by `tools/results/ladder_page.py`) |
| 16 | [../results/0.0.1/optimizations.md](../results/0.0.1/optimizations.md) | whoever changes the library | every change of the data path considered, applied or not, with its effect (*generated* by `tools/results/optimizations.py`) |
| 17 | [../results/0.0.1/memory-ceiling.md](../results/0.0.1/memory-ceiling.md) | whoever reads a rate | the ceiling the memory bus puts on the rate, by arithmetic (*generated* by `tools/results/memory_bound.py`) |
