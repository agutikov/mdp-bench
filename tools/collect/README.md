# tools/collect

What is recorded about a run beside the programs' own summaries. Read-only towards the host.

| Entry | What it is |
| --- | --- |
| `collect.py` | the collectors joined into one document |
| `run_collected.py` | runs a peer pair with the collectors |
| `sampler.py` | samples a running process |
| `procstat.py` | CPU, memory, switches and faults from `/proc` |
| `kernelnet.py` | UDP and IP counters, socket drops, softirq |
| `perfstat.py` | hardware counters through `perf stat` |
| `allocs.py` | allocation counts from the preloaded counter |
| `series.py` | stability figures from a peer's time series |
| `derived.py` | metrics derived from the above and the summary |
| `fields.py` | every key with its unit and meaning |
| `fingerprint.py` | what a measurement ran on |
| `common.py` | shared pieces |
| `example/` | a committed run record that the tests validate (data) |
