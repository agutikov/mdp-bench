# tests/metrics

Every metric's invariant, checked on runs and shown to fail when violated.

| Entry | What it is |
| --- | --- |
| `metric_checks.py` | the checks |
| `run_metrics.py` | runs peers and applies them |
| `selftest.py` | each check fails on a violation |
| `test_histogram_reference.cc` | the histogram's percentiles against a sorted reference |
| `fixtures/` | recorded runs (data) |
