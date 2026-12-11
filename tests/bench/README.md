# tests/bench

The benchmark tools on constructed inputs and counted runs.

| Entry | What it is |
| --- | --- |
| `run_bench_tests.py` | the baseline programs and the peer end to end |
| `test_runner.py` | the sweep runner |
| `test_sweep.py` | sweep files and variants |
| `test_ab.py` | the interleaved A/B take |
| `test_quick.py` | the quick set |
| `test_chain.py` | several builds in one take |
| `test_report.py` | aggregation and report |
| `test_noise.py` | the noise bound |
| `test_loss_tools.py` | `stalls.py`, `unfinished.py` |
| `test_overload_tools.py` | `overload.py` |
| `test_recovery_tools.py` | `recovery.py` |
| `test_scaling_tools.py` | `scaling.py` |
| `test_suite.py` | the suite's collection phase |
| `test_suite_manifest.py` | its manifest |
| `test_suite_report.py` | its report phase |
| `test_suite_settle.py` | what shortens a pass |
| `test_suite_guide.py` | the commands of the bench guide run as written |
| `test_validate.py` | the harness validation |
| `test_baseline_builds.py` | `baseline_builds.py` |
| `test_ladder.py` | `ladder.py` |
| `test_ladder_examples.py` | `ladder_examples.py` |
| `test_ladder_memory.py` | `ladder_memory.py` |
| `test_raw.py` | the raw programs |
| `test_raw_mdp.py` | `raw_mdp`'s delivery accounting |
| `test_mdp_calls.py` | `mdp_calls` |
| `fake_peer.py` | stand-in for `mdp_peer` |
| `fake_runner.py` | stand-in for `run.py` |
| `fake_profile.py` | stand-in for `profile.py` |
| `fake_validate.py` | stand-in for `validate.py` |
| `make_report_fixtures.py` | generator of the report's fixture runs |
| `make_suite_fixture.py` | makes a suite data directory for the report tests |
| `fixtures/` | recorded and made-up inputs (data) |
| `golden/` | expected report pages (data) |
