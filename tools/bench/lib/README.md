# tools/bench/lib

Modules of the runner, the suite and the reports; not run by hand.

| Entry | What it is |
| --- | --- |
| `__init__.py` | marks the package |
| `runner.py` | the sweep runner: refuse or run each run |
| `execute.py` | one run: processes pinned, drivers, collectors, record |
| `procs.py` | the processes of a run, killed on any error |
| `store.py` | the folder of a run, its identity and state |
| `hostenv.py` | the host as the runner reads it: environment, power, CPUs, load |
| `known_issues.py` | reads `issues.toml` |
| `older.py` | records of a build whose documents have an older layout |
| `sides.py` | a build folder as a side of a comparison |
| `ab.py` | two builds interleaved in one take |
| `ab_report.py` | the delta of build B over A |
| `quickset.py` | the quick set: take, thresholds, judgement, page |
| `aggregate.py` | raw runs to points: which runs count |
| `settle.py` | when a point stops being repeated |
| `spread.py` | the spread two invocations of a sweep must agree within |
| `noisebound.py` | reads the noise bound of `noise.json` |
| `render.py` | tables as CSV and Markdown |
| `plots.py` | plots with a source file and a stamped picture |
| `suite_manifest.py` | parses the manifest; text of `plan`, `check`, `preflight` |
| `suite_data.py` | the suite's data directory and state file |
| `suite_host.py` | what the suite reads of the host and build |
| `suite_budget.py` | the upper bound of a pass |
| `suite_reads.py` | which planned runs the report reads |
| `suite_schedule.py` | lanes of a parallel quick pass |
| `suite_select.py` | which points get a profile job |
| `suite_report.py` | the report's own readers |
| `suite_report_build.py` | makes the report from a data directory |
| `suite_report_compare.py` | two result sets against the noise bound |
| `suite_report_flags.py` | drift guard and anomaly flags |
| `suite_report_hyp.py` | crossover and hypothesis tables |
| `suite_report_notes.py` | hand-written notes held to the numbers they read |
| `suite_report_ranking.py` | the ranking of bottlenecks from profiles |
