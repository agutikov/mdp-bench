# tests

Run by `meson test` from a build of this repository ([README](../README.md)). No test judges a speed.

| Entry | What it is |
| --- | --- |
| `meson.build` | the list of tests and their suites |
| `bench/` | the runner, the suite, the readers, the ladder and the raw programs |
| `collect/` | the collectors |
| `env/` | the environment scripts, without running them for real |
| `invariance/` | the invariance command |
| `metrics/` | the invariant checks of the metric catalogue |
| `microbench/` | the microbenchmark harness |
| `mutation/` | the verdicts catch what they are meant to catch |
| `peer/` | `mdp_peer` |
| `profile/` | the profile tools |
| `results/` | the generators of the result pages |
| `run/` | the run record |
| `helper_peer.cc` | a test-only peer for the invariance harness |
| `test_allocator.py` | the build's allocator is the one the process uses |
| `test_builds.py` | `builds.py` makes and reuses build folders of clean clones |
| `test_builds_config.py` | `builds.py config` |
| `test_builds_preload.py` | `builds.py preload` |
| `test_builds_record.py` | the commits of `tools/builds.toml` are on the main line and the patched build can be made |
| `test_confirmation_cost.cc` | the memory of one confirmation entry, as the memory verdict assumes it |
| `test_delivery_ledger.cc` | the exactly-once accounting says no when it should |
| `test_operating_point.py` | `operating_point.py` on made-up runs |
