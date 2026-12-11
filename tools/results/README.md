# tools/results

The generators of the result pages. Every one reads committed takes only, measures nothing, and has `--check` (`tools/generators.list`; their test is `tests/results/`).

| Entry | What it is |
| --- | --- |
| `headline.py` | `results/0.0.1/README.md` and `headline.md` |
| `ladder_page.py` | `results/0.0.1/ladder.md` |
| `competitors_page.py` | its section on the baselines |
| `memory_page.py` | its section on the host's memory |
| `memory_bound.py` | `results/0.0.1/memory-ceiling.md` |
| `optimizations.py` | `results/0.0.1/optimizations.md` |
| `optimizations.toml` | its rows, written by hand |
| `performance_page.py` | `docs/performance.md` of the library |
| `takes.py` | reading the committed takes |
