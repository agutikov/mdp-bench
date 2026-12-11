# tests/collect

The collectors, against `/proc` of the test's own processes.

| Entry | What it is |
| --- | --- |
| `test_pair.py` | a real pair of peers |
| `test_threads.py` | per-thread CPU |
| `test_kernel.py` | kernel counters and parsers |
| `test_fingerprint.py` | the environment fingerprint |
| `test_figures.py` | figures with known answers |
| `test_allocs.py` | the allocation counter |
| `count_allocs_preload.cc` | the preloadable counter of `operator new` |
| `helpers.py` | shared by the tests |
