# Guide: from nothing to a sweep's table

The whole baseline in one command, and any later build the same way, is "The benchmark suite" below (`./run_benchmarks.sh`); the pieces after it (baselines, sweeps,
runner, report, validation) are what the suite calls, in the order one uses them by hand. Everything is run from the
repository root; nothing here needs root. What needs root is the owner's environment (`tools/env/README.md`, "The owner's
cycle"): a sweep that needs it is refused by the runner with the reason.

```
meson setup build -Dmdp_build=<mdp build folder> && ninja -C build   # once (the repository's README.md); the sweeps' programs are built by the runner itself
python3 tools/bench/plan.py --all --summary           # every committed sweep: class, status (ready or needs_owner_hardware), points x variants x repeats
python3 tools/bench/coverage.py --summary             # which sweep covers which row of the benchmark matrix; what the owner has to provide
python3 tools/bench/run.py tools/bench/sweeps/reqresp_outstanding_mtu9000.toml --dry-run --only variant=unoptimized --only value=64 --only repeat=1
                                                      # one run planned, nothing started: environment checks, the CPUs, the build, every command line
python3 tools/bench/run.py reqresp_outstanding_mtu9000 --quick --only value=16,256 --runs-dir /tmp/runs      # a short look (1 s, 1 repeat), flagged, never a result
python3 tools/bench/run.py reqresp_outstanding_mtu9000                              # the whole sweep, into runs/ (git-ignored); run again: complete runs are skipped
python3 tools/bench/report.py runs --out results                                    # tables and plots of the runs that count (add --orientation to see the others, labelled)
```

Before a measurement that is to be a result: AC power and `/sys/firmware/acpi/platform_profile` `performance` (the runner reads them,
labels every run `orientation only` when they are not so, and never changes them; `--require-performance` refuses instead), and no
other work on the host (a run records the load of its CPUs and flags a neighbour). A sweep name or a path to its `.toml` is the same
to `run.py`. `--only variant=A,B value=V,W repeat=N` runs a part. A run with an uncommitted change in the tree is flagged
`dirty_tree` and the report leaves it out. How to read a result page: "Report" below; what a run is worth: "Runner".

# The benchmark suite

`./run_benchmarks.sh` is the one start point for everything the baseline measures: it runs every benchmark one after another,
keeps all data in files of one directory, then runs scripts over that directory only and writes the report. It is a wrapper of `tools/bench/suite.py`;
it calls the tools below (`run.py`, `validate.py`, `profile.py`, `report.py` and the readers) and rewrites none of them. What it takes is the manifest `tools/bench/suite.toml`.

What it never does: run a root command or change the host (it reads the state and prints the commands you may run), read or write a drive, change the library's
`src/` or `include/` (it measures the trees you are on, committed: a dirty tree of mdp or of this repository is refused). The full run is no test: the tests run its
`smoke` profile on fixtures (`tests/bench/test_suite.py`) and these commands (`tests/bench/test_suite_guide.py`); no verdict of either reads a clock.

The commands below are run from the repository root. Blocks marked `guide-test` are extracted and run by `python3 tests/bench/test_suite_guide.py` (one of the tests) on
the fixtures of the suite's tests, with `plan`, `--profile smoke` and (with a stand-in runner, since the quick override still runs seconds a point) `--scale quick`, also with `--jobs`; in them `DATA` is the directory the last `run` or `all` made (`runs/suite-<build>-<commit12>[-smoke|-quick][-par<N>]-<n>/`:
its name is printed) and `FIRST` the first one of the block. Blocks marked `guide-owner` are not run (they take the full profile or a root step);
the test parses each of their commands with the suite's own argument parser, so a misspelled subcommand or option fails the test. Blocks marked `guide-root` must be
the commands of the manifest's `[[root_step]]` table, verbatim.

## 1. Look first, change nothing

```sh guide-test
./run_benchmarks.sh preflight                       # the state of the host, read only; the label every number will carry; the root commands you may run
./run_benchmarks.sh plan                            # every item, its number of sweep runs, what it would do on this host
./run_benchmarks.sh plan --group mdp-loss           # a part of it (groups: env, baseline, mdp-size, mdp-loss, mdp-load, mdp-scale, mdp-recovery, profile)
./run_benchmarks.sh plan --item reqresp_loss,msgsize_iops
./run_benchmarks.sh plan --profile smoke            # what the smoke profile takes
./run_benchmarks.sh plan --scale quick              # every item, the point the quick scale takes of each, and the computed bound of the pass (section 4)
./run_benchmarks.sh plan                            # ends with the computed upper bound of the full pass too (a bound, not a measurement)
```

`preflight` prints mains power, platform profile, governor of the pinned CPUs, turbo, load, free disk under `runs/`, `kernel.perf_event_paranoid`, the programs, the
build and the tree, then the label of every number of the run: **`results`** only on mains power with the platform profile and the governor `performance`, otherwise
**`orientation only, profile=<p>, governor=<g>`** in every file the suite writes. Decide the state before you start; it cannot change during a run (a run that
sees it change is set aside and taken once more). Exit 0 whatever the state is.

`plan` prints a line of totals under its table. On the host of the first baseline it reads `99 items: 76 to run (2212 sweep runs), 11 not run (environment not confirmed), 4 not run (issue), 8 not run (off by default), 0 not selected`;
re-take it with `./run_benchmarks.sh plan` (the numbers follow the host: the 11 become runs once the namespace steps of section 7 are done; the 8 are off by default: the seven validation checks, taken with `--with-validate` (section 4a, and
with it `86 to run` and `1 not run (off by default)`), and the runs of the original implementation, taken with `--with-original` (section 4b)). The runs are those of the sweep files the items select (`python3 tools/bench/plan.py --all --summary` counts each file whole); the items are the manifest `tools/bench/suite.toml`, in run order.

## 2. The subcommands

| Command | Does | Exit status |
| --- | --- | --- |
| `preflight [DATA]` | the state, the label, the root commands; with `DATA` also writes `preflight.json` and `.txt` there | 0 read; 2 something that must be readable is not |
| `plan [--group G,..] [--item ID,..] [--profile full\|smoke] [--scale full\|quick] [--jobs N] [--with-validate] [--with-original] [--variants V,..]` | the ordered items, their run counts, what each does here; with `--jobs` the lanes and per item its lane and what it waits for | 0; 2 the manifest is invalid, or `--jobs` is refused |
| `run [options]` | the collection phase into a new `runs/suite-<label>-<commit12>[-smoke|-quick][-par<N>]-<n>/` | 0 no item failed; 1 an item failed after its retries; 2 refused to start; 130 interrupted (state saved) |
| `run --resume DATA` | go on in that directory: finished items are skipped, failed ones tried again, `not run (environment not confirmed)` ones read again | as `run` |
| `report DATA [--check]` | the processing phase: `DATA/report/` from the directory alone; `--check` writes nothing and compares byte for byte | 0 written or identical; 1 differs; 2 not a data directory |
| `check DATA` | every item has data or an explicit outcome, every annotation shown is current | 0 ok; 1 a problem (`FAILED`, `GAP`, `DATA`, `MANIFEST`, `ANNOTATION`); 2 not a data directory |
| `compare A B [--out FILE] [--across-states] [--across-scales]` | two result sets point by point against the noise bound; a quick-scale or parallel set only with a set taken another way under `--across-scales` | 0 every common point inside the bound; 1 at least one outside; 2 not a result set, or one set is quick or parallel and the other is not |
| `all [run options]` | `preflight`, `run`, `report` in one new directory | the exit status of `run` |

`./run_benchmarks.sh COMMAND --help` lists the options. `run` takes: `--profile full|smoke`, `--scale full|quick`, `--jobs N` (quick or smoke only), `--with-validate` (the validation checks, off by default: section 4a), `--with-original` (the packets-per-second runs of the original implementation, off by default: section 4b), `--group`, `--item`, `--variants`, `--label NAME`, `--peer`/`--bench-dir`/`--build-dir`/`--original-peer`
(the programs, as the runner takes them), `--no-build`, `--reference COMMIT`, `--allow-dirty` (development: every run is flagged `dirty_tree`, the report leaves them out),
`--redo ITEM,..` (the item's data goes to `aside/` and it is taken again), `--include-skipped ITEM,..` (attempt an item that a known issue makes fail).

## 3. See that it works: the smoke profile

`--profile smoke` is the same code path over the items that have a `smoke` entry (nine; the validation check among them is off unless `--with-validate` is given, so eight), with the runner's smoke override (one repeat of about a second per run, every run flagged `smoke_override` and never eligible).
Its numbers mean nothing and every file it writes says `SMOKE: not results`; it shows that preflight, collection, check, report, resume and compare work on this host.

```sh guide-test
./run_benchmarks.sh all --profile smoke             # preflight, run, report; prints the directory it made (DATA below)
./run_benchmarks.sh check DATA                      # ends with `check: ok, exit 0`
./run_benchmarks.sh report DATA --check             # the report is the same bytes as the directory gives; nothing written
./run_benchmarks.sh run --resume DATA --profile smoke   # does nothing: every item `ran before`
./run_benchmarks.sh compare DATA DATA               # a data directory against itself (smoke has no medians: `no median on a side`)
./run_benchmarks.sh compare DATA results            # against the committed baseline: the points that exist on one side only are counted
```

## 4. The full run

```sh guide-owner
./run_benchmarks.sh all 2>&1 | tee logs/suite-all.txt
```

Everything the baseline takes, in one directory: the raw baselines, the reference sweeps, the size, loss, load, scale and recovery sweeps, the noise takes, the drift guard at the start and the end,
and the profile jobs. Nothing else heavy may run on the host meanwhile: the runner flags a neighbour and the suite sets that run aside and takes it again once. Exit 0: no item failed; 1: at least one failed (read the
lines `failed` of the table at the end: an item is run twice, recorded, and the suite goes on); 130: interrupted. **Interrupt or crash: `run --resume`**, never a new `run`:

```sh guide-owner
./run_benchmarks.sh run --resume runs/suite-unoptimized-<commit12>-1       # the directory records its own arguments (profile, variants, label, --reference)
./run_benchmarks.sh report runs/suite-unoptimized-<commit12>-1
./run_benchmarks.sh check runs/suite-unoptimized-<commit12>-1
```

A resume refuses (exit 2) a directory whose commit, dirty flag, manifest, profile, scale or jobs differs from the present tree and the options: it will not mix two builds, two scales or two numbers of jobs in one directory. `--redo ITEM` takes one item again.

### How long it can take: the bound and the budget

`plan` ends with three lines for the full scale: the **upper bound** of the pass (every point at its largest number of repeats), the **expected** pass (below) and by how much each exceeds the budget of the manifest (`[full] budget_s`). Both are computed from
the manifest and the sweep files, and from the committed runs of `results/`; no clock is read. `python3 tools/bench/suite_cost.py bound` prints the same per item.

```sh guide-test
./run_benchmarks.sh plan --group mdp-size           # ends with the upper bound, the expected pass and the budget
```

### A point stops being repeated once its spread is inside the noise bound

At the full scale a repeat above the third is **not taken** when the counted runs of the repeats before it are at least three and their spread, (largest - smallest) / median of the primary metric, is within the point's bound of a noise file
(`tools/bench/lib/settle.py` states the rule; a run counts when the report would put its number into a median). The directory holds the file it is stopped by, `settle-noise.json`, a copy of the committed `results/noise.json` made when the directory
is started (`[settle] noise`), so a resumed pass decides what the interrupted one would have; its hash is in `suite.json` and a resume refuses a copy that changed. The smallest number of repeats is `[settle] min_repeats`, the largest the sweep file's.
A run that was taken is never discarded. An item whose points are read for something the spread of a rate says nothing about (the noise takes and the sweeps the bound is derived from, the drift guard, loads, recovery, stalls, unfinished runs) takes
every repeat and says why in the manifest (`all_repeats`); the manifest is refused when such an item does not.

The runner says which run it did not take and why (`not taken: settled by 3 counted runs (spread 1.98 % within 6 %)`), the item's record counts them, `check` fails with a `REPEATS` line when a planned repeat is missing that the runs before it do not
account for, and the report's noise section has the table "Repeats a point took", with every point that took all its repeats without getting within the bound. Medians of a point that stopped are of fewer runs (`n` is a column of the tables).
`python3 tools/bench/suite_cost.py replay` applies the rule to the committed runs and prints, per sweep, how many runs it would take and how far the median of those is from the median of all of them. A sweep run by hand takes every repeat unless
`run.py --settle NOISE.json` is given; the quick scale and the smoke profile take one.

### No run the report never reads

`python3 tools/bench/suite_cost.py reads` lists every class of planned run (item, directory, sweep, variant) with what of the report reads it, asked of the report's own readers (`tools/bench/lib/suite_reads.py`); a class nothing reads makes it exit 1,
and a test (`tests/bench/test_suite_settle.py`) holds the manifest to none. An item that is off by default may have such runs (section 4b).

The short form of a first full run is section 8 below.

### The quick scale: a pass over every item that fits a budget

`--scale quick` (`all --scale quick` is meant to take 10 to 15 minutes) runs **every sweep item the full profile runs, in the same order, at its smallest cover**: per sweep ONE point (the middle value of
what the item selects: not the smallest or the largest, the ends of a range), every variant of it, one repeat, with the runner's `--quick` override (1 s of load, the 0.5 s of warm-up inside it, `quick_override`, never eligible); the drift guard's two
ends and the noise takes likewise. A profile job takes one take with the profile tool's short windows (`--smoke`), and only the jobs of a **named subset** (eight of the 32: the base job of each family; the manifest marks them
`quick = { seconds = N }`, the measured seconds of the take) are taken; the other 24 (the what-ifs, the other points and the heaviest jobs) are `not selected (quick)` in `plan`, which names them. The eviction probe runs its quick command (one point of three). The build and the captures have nothing to shorten.
The validation checks (when taken: section 4a) have no short form and run as at the full scale. It is for issue out whether the whole suite and its report work on a build; it is not a measurement.

**A point that cannot work in the window is named in the manifest.** The middle value is the rule, an entry's `quick_only = [..]` the exception, and it is used where the middle point cannot give a record in 1 s of load: `reqresp_outage` takes the outage of 0.5 s (the middle,
2 s, drops every datagram of the whole window: no request completes), `peers_iops-udp_mmsg` and `topology_iops-baselines` take one sender (raw UDP from several unpaced senders waits for an end marker the kernel dropped, udp-oneway-several-senders-no-end). The original has no summary, only a rate line a second, so its quick
run lasts for the lines it keeps (3 s, `runner.original_kill_at`); a run with a rate of 0 is a measured zero, not a damaged record.

**The first lever is parallelism** (with the quick scale what matters is that every benchmark can run, give readable numbers and end without a bug or an error, not what the numbers are):
without `--jobs` the quick scale takes **one lane for each 5 cores the host lets a lane take** (at most 8; none, so one item at a time, on a host with room for fewer than two lanes or without `taskset`, or when
the item `build` is not selected and `--no-build` is not given), so `./run_benchmarks.sh all --scale quick` is parallel without a flag and `--jobs 1` runs one item at a time (next section). Lanes
need not fit an item: an item that needs more cores than its lane has **runs in the lane anyway, its processes sharing the lane's CPUs** (the runner's `choose_cpus` with overcommit, flag `cpu_overcommit`
on every such run, never eligible). Only what must look at the whole host runs alone. What the quick pass asks is that every item runs, every run record is valid, `report` and `check` are ok; an item that **fails in
a lane** (it may fail only because it shares the host) is taken again alone, with its first data under `aside/`, once the lanes are empty: it is then `ran`, its record says `retaken_alone` and
why it failed first, and the end of the pass lists it; one that fails alone too is a failure.
A profile job in a lane is given `--parallel N` as a runner is: a lane narrower than its CPU budget is used whole, the processes sharing it (note in `summary.txt`), and the job waits `profile.GRACE_S` (60 s) beyond the load's end, longer than the peers' own drain timeout.

It fits by construction, not by hope: a run costs its load window plus an overhead that does not depend on the window (the neighbour reading, the start and the drain of the processes, the collectors, the record), so a quick pass is bounded by
the number of its runs. `plan --scale quick` prints the **computed upper bound** of the pass, sequential and with the lanes of the plan (by default those of this host), from the manifest's measured constants (`[cost]`) and the sweep files, and a test
(`tests/bench/test_suite.py`, `test_quick_budget`) fails when the bound of the default pass, and the sequential one, is above the budget (`[quick] budget_s`, 15 minutes). The bound counts the runs that end by themselves; a run that does not is declared stuck 60 s after its
window and taken again once, and an item taken again alone after failing in a lane adds its own time. The full pass is bounded the same way (above). The constants are re-taken with `python3 tools/bench/suite_cost.py measure --check DIR`.

```sh guide-test
./run_benchmarks.sh plan --scale quick              # the items of the full plan, each with how it is shortened
./run_benchmarks.sh run --scale quick --item msgsize_iops,drift-start,validate-loss,profile-reqresp_open1   # a part of it
./run_benchmarks.sh plan --scale quick --item msgsize_iops,reqresp_offered_load   # the point each takes, and the bound of these two
./run_benchmarks.sh check DATA                      # the head of its text names the scale
./run_benchmarks.sh run --resume DATA --item msgsize_iops,drift-start,validate-loss,profile-reqresp_open1   # does nothing: every item `ran before` (--scale full on this directory is refused, exit 2)
```

```sh guide-owner
./run_benchmarks.sh all --scale quick 2>&1 | tee logs/suite-quick.txt   # preflight, every item shortened, report: runs/suite-unoptimized-<commit12>-quick-<n>/
./run_benchmarks.sh run --resume runs/suite-unoptimized-<commit12>-quick-1                  # after an interruption
```

What the scale changes in the data and the report: the label of every number is `QUICK SCALE: not results; orientation only, profile=<p>, governor=<g>` (just `QUICK SCALE: not results` where the host would give
results) in `suite.json`, `preflight.txt`, the captures and every page of the report; the directory name ends `-quick-<n>`; each item records in `suite.json` how it was shortened. The tables of a quick directory
hold the runs as orientation numbers (the runner's own marking on every table and plot: `ORIENTATION ONLY ... --quick override`). **No noise bound is derived** from a quick directory (its takes B and C are
runs of one repeat of 1 s and say nothing of the noise of full runs): the report says `not derived: QUICK SCALE`, the tables use the sweeps' own spread limits, and a bound taken from a full directory
can be given with `report DATA --noise FILE`. The notes written against full numbers are not shown. `compare` refuses a quick set against a full one (and against the committed `results/`) unless `--across-scales`
is given, and then marks the comparison. `--profile smoke` and `--scale quick` are exclusive (two shortenings of the same runs); `--group`, `--item` and `--variants` combine with the scale. A resume of a directory
at another scale is refused.

### Parallel quick passes: `--jobs N`

At the quick scale `--jobs` defaults to the host's number of lanes (above); `--jobs N` sets it, `--jobs 1` takes the items one after the other. Parallelism takes **independent items at the same time**, each pinned to the CPUs of its own
lane, instead of one after the other. It is for issue out whether the suite and its report work on a build, never for a measurement, so **it is refused (exit 2) with the full scale**: items that run at the same time share the caches, the loopback, the memory
bandwidth and the power budget of the host, and every number taken beside another would be invalid. It goes with `--scale quick` or `--profile smoke`; `plan` shows what it would do, first:

```sh guide-test
./run_benchmarks.sh plan --scale quick --jobs 4     # the lanes (CPUs), and per item: alone or the lane, and what it waits for
./run_benchmarks.sh run --scale quick --jobs 2 --item build,drift-start,msgsize_iops,msgsize_bulk,reqresp_loss,drift-end   # two items at a time where nothing makes one wait
./run_benchmarks.sh check DATA                      # the head of its text names the jobs
./run_benchmarks.sh run --resume DATA --item build,drift-start,msgsize_iops,msgsize_bulk,reqresp_loss,drift-end   # takes the directory's jobs and lanes; does nothing here: every item `ran before`
```

```sh guide-owner
./run_benchmarks.sh all --scale quick --jobs 4 2>&1 | tee logs/suite-quick-par.txt   # preflight, every item (the build first), report: runs/suite-unoptimized-<commit12>-quick-par4-<n>/
./run_benchmarks.sh run --resume runs/suite-unoptimized-<commit12>-quick-par4-1       # after an interruption: the same lanes
./run_benchmarks.sh run --scale quick --jobs 4 --no-build --peer build/bench-release/src/peer/mdp_peer --bench-dir build/bench-release/tools/bench --item reqresp_loss,blocksize_iops   # programs already built
```

What it does, in short:

* **Lanes.** The host's physical cores (the hardware threads of a core together; the core of CPU 0, where interrupts land, in none) are dealt round robin into `N` lanes (at most one per core). An item runs under `taskset -c LANE`, and the
  runner (and the profile tool) choose their CPUs among the lane's, so nothing else changes. An item needs its CPU budget and one more core (the runner's own; the sweeps with a budget of 4 need 5); an item that needs more than the lane has
  **runs in the lane anyway**, its processes sharing the lane's CPUs (flag `cpu_overcommit`, never eligible), and `plan` names them (`lane (9 cores, shared)`); fewer than two lanes is refused.
* **Alone.** The build, the captures, the validation checks (when taken: with them off they are not in the schedule), the eviction probe and the drift guard's two ends (they look at the whole host), an item that needs a root step (shared host state: the namespaces and the like), and an item that
  would build the original run alone: they wait for everything before them and hold back everything after them.
* **Order only where it matters.** An item of the same sweep (a noise take after its reference take) waits for the earlier one, a profile job for every sweep before it (the selection rule reads their data),
  everything for the last alone item before it. A failed item does not stop the others; one that failed in a lane is taken again alone at the end (`retaken_alone`, listed); the exit status and `check` are as for a sequential run.
* **The builds.** The runners of the lanes build nothing, so the programs are built before: the item `build` is part of the run (`all` has it; with `--item` name it first), or give `--no-build` with the programs.
* **Label and data.** The label of every number is `QUICK SCALE: not results; PARALLEL xN: not results; ...` (`SMOKE: not results; ...` with the smoke profile); the directory ends `-par<N>-<n>`; `suite.json` records
  `jobs`, `lanes` and per item its `lane` and `cpus`; every run taken in a lane is flagged `parallel_override` (never eligible); the report names the jobs, shows no note and derives no noise bound.
* **The neighbour flag.** In a lane `noisy_neighbour` does not set a run aside (a retake would meet the same neighbours); the run keeps the flag, the item lists it as still flagged and the report leaves it out.
  An item that runs alone keeps the whole rule.
* **Resume and compare.** A directory keeps its jobs: `run --resume DATA` takes them (another `--jobs` is refused, exit 2). `compare` refuses a parallel set against a set taken another way unless `--across-scales`.

### 4a. The validation checks are off by default: `--with-validate`

The seven `validate-*` items (`placement`, `netem`, `loss`, `calibrate`, `warmup`, `repro`, `noise`: known-answer checks that the harness measures what it claims: "Validation of the harness" below)
are **not taken unless asked for**: `plan`, `run` and `all` leave them out and record each as `not run (off by default: --with-validate)`, an outcome `check` and the report accept. The report
says so where a reader looks: the state section has the row `validation of the harness: not taken`, and the section `env` says which checks were not run; nothing else in the report reads them (the noise bound is
derived from the takes B and C of the sweeps, not from `validate-noise`). Take them with the flag, or later in the same directory:

```sh guide-test
./run_benchmarks.sh plan --group env                # the seven validation checks: `not run (off by default: --with-validate)`
./run_benchmarks.sh plan --group env --with-validate   # the same with the seven taken
./run_benchmarks.sh plan --item validate-loss       # a check named with --item runs without the flag
./run_benchmarks.sh run --scale quick --item msgsize_iops,drift-start   # the default: nothing of the validation is taken (a part of the suite, quick, for the example)
./run_benchmarks.sh check DATA                      # ends with `check: ok, exit 0`
./run_benchmarks.sh run --scale quick --with-validate --item validate-placement,validate-netem,msgsize_iops,drift-start   # a new directory with two of the checks taken
./run_benchmarks.sh run --resume DATA --with-validate --item validate-placement,validate-netem,msgsize_iops,drift-start   # does nothing: every item `ran before`
./run_benchmarks.sh check DATA                      # ends with `check: ok, exit 0`
```

```sh guide-owner
./run_benchmarks.sh all --with-validate 2>&1 | tee logs/suite-validated.txt   # the full run with the harness's own checks (they read the clock and take a long while; they are never among the tests)
./run_benchmarks.sh run --resume runs/suite-unoptimized-<commit12>-1 --with-validate   # a directory taken without them, validated afterwards
```

An item named with `--item` (or `--redo`) runs whatever the flag, because you named it; `--group env` does not name its items, so with the flag off the seven stay out; `--with-validate` takes all seven in any
selection. With `--jobs` the checks run alone and hold the other items back, so with them off those barriers are not in the schedule (`plan --jobs` shows it). A resume keeps the switch of its directory and
`--with-validate` on a resume adds it. `check --complete` still lists the seven as `INCOMPLETE`. The manifest names the switch per item (`switch = "validate"`), so a data directory taken before this default (another
manifest hash) is refused by `run --resume` (exit 2): take a new directory.

### 4b. The runs of the original implementation are off by default: `--with-original`

The item `cores_iops-original` takes the preserved original implementation (the build `original` of `tools/builds.toml`) on the packets-per-second sweep. The original writes a rate line a second and no run record, so **no figure of the report is made of its runs**: the item is
`not run (off by default: --with-original)` unless asked for, with the flag or by naming it (`--item cores_iops-original`). Take it when the original's packets per second are to be compared by hand (`tools/compare_original/run.py` is the pinned comparison).

```sh guide-test
./run_benchmarks.sh plan --group mdp-size --with-original   # the same group with the original's runs taken
```

## 5. The data

```
runs/suite-<label>-<commit12>[-dirty|-smoke|-quick][-par<N>]-<n>/        git-ignored; <label> the build under test (default unoptimized); <n> the next free number
  suite.json            the state, written after every item: profile, scale, jobs and lanes, variants, label, build, preflight, per item outcome, attempts, runs, runs not taken because their point settled (and lane and CPUs when parallel)
  manifest.toml         the manifest as the run read it
  settle-noise.json     the noise bound the directory's points stop by (full scale only; section 4)
  preflight.json, preflight.txt, env/, validate/          the host and the harness's known-answer checks
  runs/<sweep>/<run>/   the runner's raw runs; noise/take-b, take-c and drift/start, drift/end likewise
  profiles/<job>/       the profile jobs (perf, /proc, allocations, system calls); the flame graphs are made in the report
  probes/, items/<id>/  the probe's file; per item the command, the log of every attempt
  aside/                runs set aside (flagged) and what replaced them
  report/               written by `report`
```

An item's outcome is one of `ran`, `failed`, `interrupted` (the suite was stopped by Ctrl-C while it ran: `run --resume` takes it again), `not run (environment not confirmed: <need>)`, `not run (known issue ID)`, `not run (off by default: --with-validate)` or `(off by default: --with-original)`, `not selected`: **no item is silently missing**. `check DATA` prints the table and the
command that takes each `not run` item; a problem line says what is wrong (`FAILED` an item that failed twice, `GAP` an item the run never reached or that was interrupted, `DATA` a folder is gone, `REPEATS` a planned repeat is missing that the stop rule does not account for, `ANNOTATION` words of a note that no longer match the number).

## 6. Reading the report

`DATA/report/report.md` is the page to open; `./run_benchmarks.sh report DATA` writes it again, byte for byte, from the directory alone. In reading order:

* **The label and the check verdict at the top.** Every number says whether it is a result or orientation only, and why; a `check` problem is printed before any table.
* **One section per subject** (`sections/`: state, environment, noise bound, raw baselines, primary workload, sizes, loss, load, scalability, recovery, profiles and bottleneck ranking, drift and anomaly flags, hypotheses, limitations, not run and the commands).
  Every number is a row of `tables/<sweep>.csv` (`sources.json` ties them); the rule that made each statement is printed with it. "Within noise" is the ratio of medians against the noise bound of the row's class, the bound derived from the suite's own three takes
  of the reference sweeps; a crossover is the interpolated point where a library curve crosses a baseline's, with the interval the two points' bounds allow.
* **Flags, not verdicts.** `derived/anomaly-flags.md` lists a bimodal point, a spread above the bound, an ineligible or failed run, a run of another build; `derived/drift-guard.md` says whether the machine drifted between the start and the end. Whether a flag
  is a known issue is yours (`tools/bench/issues.toml`).
* **Notes beside the rows they were written for.** Curated words (`--annotations DIR`, default `tools/bench/annotations`, which may be absent; the format is the head of
  `tools/bench/lib/suite_report_notes.py`) are shown, and checked, only for a directory whose build is the notes' reference (`--reference`, below); one whose number moved beyond its tolerance is
  printed marked `STALE`. `annotations.md` is the checklist of the manifest's `[[bl]]` numbers (BL-1 to BL-24): the row, the number now and the number the words were written against.
* **Not run, not tested, and the commands** (`sections/notrun.md`): each item the host did not run with the command that takes it.

## 7. `--reference`, another build, `compare`

Notes and the BL checklist are written against one build. `--reference COMMIT` records that this run is that build (or one whose library tree, `src/` and `include/` of mdp, is the same:
`git -C <mdp> diff --quiet 5ad1091fd181 HEAD -- src include`); without it no note is shown and none is checked, which is what you want for any other build (it gets its own notes with `report --annotations DIR`, or none).

```sh guide-test
./run_benchmarks.sh all --profile smoke --reference 5ad1091fd181949ea313d01b187d5c60195a03c4
```

To measure another build of the library: build it, commit, then run the suite with the variant `unoptimized` (the name the sweep files give the library under test) and a label for the directory, and
compare the two directories. The baselines' rows (`tcp_framed`, `udp_mmsg`, iperf) are not taken again: `--variants unoptimized` runs the library's rows only, and `compare` reads the baselines from the directory it is given.

```sh guide-test
./run_benchmarks.sh all --profile smoke                                       # the baseline build: FIRST
./run_benchmarks.sh run --profile smoke --variants unoptimized --label mybuild --peer build/bench-release/src/peer/mdp_peer
./run_benchmarks.sh report DATA
./run_benchmarks.sh compare DATA FIRST                                        # the new build against the first, point by point
```

```sh guide-owner
tools/bench_build.sh                                                           # prints the benchmark build's mdp_peer path
./run_benchmarks.sh run --variants unoptimized --label changed --peer <mdp_peer>
./run_benchmarks.sh report runs/suite-changed-<commit12>-1
./run_benchmarks.sh compare runs/suite-changed-<commit12>-1 runs/suite-unoptimized-<commit12>-1 --out /tmp/delta.md
```

`compare A B` takes two data directories or a committed `results/` folder; it compares every point that exists on both sides **in the same power state** against the larger of the two sets' noise bounds and lists the points of another state
under "Not compared: the states differ" (`--across-states` compares them too, each marked). Exit 1 means at least one point is outside the bound: it is the answer, not a failure of the suite. A difference between two builds on a state that
`orientation only` labels is orientation too.

## 8. The first full run, short form

Nothing needs root; commit first.

```sh guide-owner
./run_benchmarks.sh preflight                                                  # 1. decide the state (section 9 turns more on); it cannot change during the run
./run_benchmarks.sh plan                                                       # 2. what will run on this state; more after the namespace steps
./run_benchmarks.sh all --reference 5ad1091fd181949ea313d01b187d5c60195a03c4 2>&1 | tee logs/suite-all.txt    # 3.
./run_benchmarks.sh check runs/suite-unoptimized-<commit12>-1                 # 4. read FAILED, GAP, DATA, ANNOTATION lines
./run_benchmarks.sh report runs/suite-unoptimized-<commit12>-1 --check        # 5. stable
./run_benchmarks.sh compare runs/suite-unoptimized-<commit12>-1 results --out runs/suite-unoptimized-<commit12>-1/compare-manual.md                              # 6. agreement with the manual baseline
./run_benchmarks.sh compare runs/suite-unoptimized-<commit12>-1 results --across-states --out runs/suite-unoptimized-<commit12>-1/compare-manual-across-states.md
```

On a state other than the manual baseline's (each page of `results/` records the state its runs were taken in) `ANNOTATION` lines and differences are expected and are reasons, not issues: that is what the
two `compare` files separate. A difference that nothing explains is a known issue first (`tools/bench/issues.toml`), then a fix.

## 9. Not in the suite, and what turns skipped items on

Not in the suite, each with its reason and the command by hand in `suite.toml` (`[[out]]`): the netem read-back of the harness (root and the namespaces), the sleep-constant probe
(it builds a scratch copy with one constant changed; the suite measures only the tree under test), kernel-side profiles and `perf lock`/`bpftrace` (root), the pinned comparison of the preserved original (a tool of its own; the original is a
variant of `cores_iops`, off by default: section 4b), drive I/O (never without the host owner's consent) and what no sweep, tool or driver covers ("not tested", listed in the report). A row a known issue makes fail by itself (raw UDP through the shim, shim-overrun-raw-udp; raw UDP from several
senders, udp-oneway-several-senders-no-end; the baselines' fan-out, baselines-no-fan-out) is `not run (known issue ID)`; `--include-skipped ITEM` attempts it.

On a host that is not in the confirmed state the suite does not refuse: it runs what it can, labels every number `orientation only, <state>`, and records each item that needs the owner's environment as `not run (environment not confirmed: <need>)`
with the command that takes it; a later `run --resume DATA` reads the state again and takes those items once the step is done. `preflight` prints what the host reads for each need.
The commands the owner may run (the suite never does), as `preflight` prints them (the table `[[root_step]]` of the manifest, held by the test):

```sh guide-root
powerprofilesctl set performance
sudo cpupower frequency-set -g performance
sudo tools/env/netns.sh --mtu 1500 up
sudo tools/env/netns.sh --mtu 9000 up
sudo tools/env/mtu_netns.sh run
sudo tools/env/offload.sh --all off up
sudo tools/env/sysctl.sh --buffers 33554432 up
sudo tools/env/sysctl.sh down
sudo sysctl -w kernel.perf_event_paranoid=1
```

`tools/env/README.md` ("The owner's cycle") says what each does and how to undo it. After a step, `./run_benchmarks.sh preflight` shows the need as `ready`, and `run --resume DATA` takes the items it enables. Every row that was not run
by the state the suite found is in the report's not-run list; the manual baseline's list is the same eleven plus four issues.

## 10. Keeping a run

A run you want to keep is copied into its own folder of `results/suite/`, never mixed with the manual baseline's files of `results/`:

```sh guide-owner
N=suite-unoptimized-<commit12>-1                                               # the name of DATA
mkdir -p results/suite/$N
cp runs/$N/suite.json runs/$N/preflight.txt results/suite/$N/ && cp -r runs/$N/report results/suite/$N/report
cp runs/$N/compare-manual*.md results/suite/$N/ 2>/dev/null
```

Commit `results/suite/$N`. `compare DATA2 results/suite/$N` reads it later as a result set. The raw runs stay in `runs/` (git-ignored); without them the report cannot be derived again, only read:
`report DATA --check` is the proof that a kept report is the run's. A copy of the raw directory outside the repository is your step (`tar -C runs -cf - suite-... | zstd -T0 -o <path>`).

# Baselines

What MDP is measured against, on the same payloads and with the same outputs as `mdp_peer`. What each of the three transports' programs gives and does not give, its flags and
its tuned set: [docs/baselines.md](../../docs/baselines.md).

| Baseline | What it is | Build | Self-test |
| --- | --- | --- | --- |
| `udp_mmsg` | raw UDP, `sendmmsg`/`recvmmsg`, a message cut into datagrams of `--chunk`, `--batch` 1 (unbatched) to many; no reliability | meson target `tools/bench/udp_mmsg` | `meson test -C build bench` |
| `tcp_framed` | 4-byte length-prefixed messages over TCP, one connection per sender/receiver pair, `--batch` frames per `writev`, `--cork`, `--nodelay`, `--bufsize` 64 B to 16 MiB per `read` | `tools/bench/tcp_framed` | same |
| `sctp_msg` | a message an SCTP `sendmsg` on a one-to-one socket, `sendmmsg`/`recvmmsg`; the transport keeps the boundaries | `tools/bench/sctp_msg` | same; skipped where the kernel has no SCTP |
| `iperf.py` | iperf2 (`iperf` in PATH, version 2.x) on loopback, TCP or UDP; its numbers are parsed into a run record | none | same; skipped with a message when iperf2 is absent |
| `raw_mem`, `raw_mmsg`, `raw_tcp` | the raw limits: memory bandwidth, UDP with `sendmmsg`/`recvmmsg`, TCP with `writev`; a busy loop over a pool, counters only, no payload of the peer, no verdict ([docs/raw-programs.md](../../docs/raw-programs.md)) | `tools/bench/raw_*` | `meson test -C build raw_programs ladder ladder_memory` |

Run one pair as a run record (`run.json` and `series.csv`, checked by `tools/validate_run.py`), with the collectors of
`tools/collect` attached to both processes:

```
python3 tools/bench/baseline.py tcp_framed --out /tmp/r --pattern reqresp --size 4KiB --outstanding 64 --count 20000
python3 tools/bench/baseline.py udp_mmsg   --out /tmp/r --profile bulk --count 50 --rate 100
python3 tools/bench/baseline.py sctp_msg   --out /tmp/r --size 4KiB --count 20000
python3 tools/bench/iperf.py tcp --out /tmp/r --size 1024 --count 100000     # or: iperf.py udp --rate-bps 1e9 --duration 5s
python3 tools/bench/iperf.py --version                                       # "unavailable (reason)" and status 3 when there is none
```

`baseline.py` finds the binaries in `build/tools/bench` (or `--bench-dir`, `MDP_BENCH_DIR`) and `mdp_peer` in
`build/src/peer` (or `--peer`, `MDP_PEER`): the verdicts of every run are judged by `mdp_peer --evaluate`, the one place
the rules are written. Exit status: 0 written and no verdict failed, 1 a verdict failed, 2 the run or the record is broken,
3 unavailable.

## What they share with mdp_peer

* the payload: header, fill and CRC-32 of `src/peer/payload.*`, the per-source sequence rules of `src/peer/verifier.*`, the
  summary, verdict evidence and CPU window of `src/peer/summary.*`, `verdicts.*`, `cpu.*`, `sampler.*`. These do not include
  the library (`tools/check_baselines.sh` holds it: the only header of `include/mdp` a baseline sees is `histogram.h`, the
  percentile estimator, and nothing links `libmdp`).
* the flags that name a load: `--pattern`, `--profile` (`iops` 64 B, `bulk` 1 MiB), `--size`, `--count`, `--duration`,
  `--outstanding`, `--rate`, `--expect-sources`, and the outputs `--json`, `--csv`, `--summary-csv`, `--verdicts`.
* `--hold`: after the outputs are written the process prints `holding` and waits for its standard input to close; `baseline.py`
  uses it so that the collectors take their last sample of a live process with its final memory (the verdicts compare it with
  the process's own last reading), whatever the load of the host.
* a corrupted-byte negative test: `--inject-corruption N` flips one bit of every Nth message after its checksum; the
  receiver's integrity verdict fails and its exit status is 1.

## What differs, and the labels

* No transport of these confirms a message. At the end of a run the receiver sends the sender a report (the number of good
  messages of its stream); the sender counts those messages as confirmed and the rest as timed out. Over loopback TCP
  nothing is lost; raw UDP loses what the socket buffers drop, and that fails `loss_accounting` honestly.
* `udp_mmsg` has no delivery guarantee: its rates are labelled `wire rate`. `tcp_framed`'s sender is `wire rate` (bytes
  handed to the kernel), its receiver `goodput` (verified).
* iperf2 does not fill, number or check the data: `verify` is false, `integrity` and `unique_delivery` are unavailable, the
  run is not eligible for goodput claims, every rate is labelled `wire rate`. A message is one write of `--size` bytes.
  The version of iperf is in the fingerprint (`tools.iperf`) and in `library_config`.
* A message is one `send()` or `receive()` of the application; `cpu_ns_per_msg` counts the responses a responder sends.

The ladder: `ladder.py take` takes everything the ladder of raw limits is made of in one command (the raw programs and the baselines, `raw_mdp`, `mdp_calls`, `mdp_peer` over its
settings, a profile; what and under which conditions: [raw-programs.md](../../docs/raw-programs.md#the-ladder)), each cell with the host state before and after it (a cell on which mains
power went offline is thrown away and taken again) into `results/ladder/`; `ladder.py ab` and `ladder.py audit` compare two settings of a raw program alternately, six rounds, and judge
the delta against twice the largest spread of the same setting against itself (`ladder_audit.toml`). The page that reads the takes is made in the repository that holds the memory model.

Numbers from a laptop on the `balanced` profile are orientation only.

# Sweeps

A sweep is one TOML file in `tools/bench/sweeps/` (Python 3.11 or later reads it with `tomllib`): variants, ONE varied
parameter, everything else pinned. The matrix of the benchmark plan is a list of such files, not a Cartesian product.

```
python3 tools/bench/sweep.py FILE...               # validate (all errors of a file, each with the table and the key)
python3 tools/bench/plan.py FILE... --dry-run      # every run: environment commands, build, processes' command lines
python3 tools/bench/plan.py --all --summary        # one line per committed file: class, status, points x variants x repeats
python3 tools/bench/plan.py FILE --json            # the same as JSON (what a runner reads)
python3 tools/bench/coverage.py [--check]          # sweeps/COVERAGE.md: each entry of the matrix -> files -> status
python3 tests/bench/test_sweep.py                  # parser, plans, matrix
```

```toml
name = "reqresp_loss"            # the file name without .toml
description = "..."
class = "reqresp"                # reqresp | iops | bulk
status = "ready"                 # ready | needs_owner_hardware | out
reason = "..."                   # required unless ready
needs = ["root-environment"]     # what the host owner provides, required for needs_owner_hardware
labels = ["loopback-only"]       # text carried into every result of the file
variants = ["unoptimized"]       # see the table below

[vary]                           # exactly one parameter, at least two values, in this order
parameter = "loss"
values = [0, 0.1, 1, 5]          # numbers or text with units: "4KiB", "10ms", "0.1%"

[pinned]                         # every other parameter without a default; the others may be pinned too
pattern = "reqresp"
size = "4KiB"
outstanding = 64
cores = 4                        # the CPUs the processes of a run may use together: the same for every variant
mtu = 9000
block_size = "4KiB"              # MDP: also max_message_size ("max"), checksum, buildtype

[run]
repeats = 5                      # at least 3
warmup = "2s"                    # left out of the rates, shorter than the duration
duration = "10s"

[environment]
kind = "loopback"                # loopback | netns | physical
loss_via = "library"             # loopback only: library (mdp_peer's filter) or shim (tools/udp_shim.py)

[spread]                         # what two invocations of the sweep agree within
statistic = "range_over_median"  # or iqr_over_median
limit = "10%"

[collectors]                     # optional: sections of the collectors' document; process, kernel, derived always
[eligibility]                    # optional: what makes a run ineligible; verdicts always
```

Parameters (`sweep.py` `PARAMS`: unit, range and default of each): `pattern`, `size`, `answer_size`, `block_size`
(`from_mtu`: the network form of the MTU, 1 KiB at 1500, 4 KiB above), `max_message_size`, `checksum`, `buildtype`, `mtu`,
`loss`, `rtt` (`native` or a time), `peers`, `topology` (`1:1`, `N:1`, `1:N`, `N:N`; N is `peers`), `cores`, `sockbuf`,
`outstanding`, `offered_load` (percent of the closed-loop maximum the runner calibrates for the same point, `max`, or
`overload` = 150 % of it), `offload`, `tcp_buffer`, `transfer` (a large transfer to the same responder, one message at a
time), `duplication`, `reorder`, `burst_loss` (`"PCT:LEN"`), `outage`, `burst_drop` (datagrams dropped once in a burst),
`peer_restart` (seconds a killed responder stays down), `consume_only` (`on`: the MDP peers neither write nor read the payload, `mdp_peer --consume-only`; the quick set's consume-only points), `memory_limit` (bytes, or `auto`: the library key of the MDP peers; each context writes all of it at its start, so the sweeps of many processes set it, and `auto` gives every process of a run what the run's largest context needs; the plan also gives every MDP peer `max_peers` = the run's largest number of peers and two spare, which is what makes the window of ids a peer holds as large as the keys allow; a comparison of two revisions leaves a key out for the build that does not list it), `api` (`batch`: the MDP peers use the batch calls, `mdp_peer --api batch`; `tools/bench/quick_batch.toml`), `hold` (seconds one chosen request is held back: every transmission of it is dropped by `tools/udp_shim.py`, which is then on the path; `0s` holds nothing and is the reference), `heterogeneous` (named per-peer recipes).

## Classes

Reports and plots never share an axis across classes.

| Class | Result | Rules the parser holds |
| --- | --- | --- |
| `reqresp` | requests per second, round trip p50/p99/p99.9, CPU per request (the primary workload) | pattern `reqresp`, `outstanding` pinned or varied, any size |
| `iops` | messages per second, CPU per message, tail latency | pattern `uni` or `bi`, sizes 64 B to 1 KiB |
| `bulk` | goodput in GB/s, CPU per byte | pattern `uni` or `bi`, sizes 1 MiB and up |

## Variants

| Variant | What | Builds with | Takes | Label |
| --- | --- | --- | --- | --- |
| `original` | the preserved original: positional arguments `LISTEN_ADDR PORT [PEER_ADDR PORT]` only, 1 KiB datagrams, killed when the duration is over | `tools/build_original.sh` (the build `original` of `tools/builds.toml`) | `cores` only; size 1 KiB, pattern `uni` | unreliable data, packets per second only, not verified |
| `unoptimized` | this tree, `mdp_peer` | `tools/bench_build.sh` | every parameter | |
| `tcp_framed` | length-prefixed messages over TCP, one connection per pair | `tools/bench/tcp_framed` | no answer size, transfer, burst drop, restart; loss only from netem | goodput at the receiver |
| `udp_mmsg`, `udp_raw` | raw UDP, 32 datagrams per call, or 1 | `tools/bench/udp_mmsg` | as `tcp_framed` plus socket buffers; loss by the shim | wire rate, no reliability |
| `iperf_tcp`, `iperf_udp` | iperf2 pair driver `iperf.py` | none (iperf2 in PATH) | size, cores, socket buffer, offered load (UDP), network; one pair; UDP at most 65507 B | wire rate, not verified, not eligible |

A variant that does not honour a parameter of the sweep (a non-default pinned value or the varied one) fails the file.

## Environments and status

`loopback` (MTU 65536; `tools/env/loopback.sh check`), `netns` (`tools/env/netns.sh`, `netem.sh`, `offload.sh`, `sysctl.sh`;
the MTU is pinned or varied, at most 65535), `physical` (the owner's hosts, `description` says which). On the loopback,
loss, duplication, reordering, burst loss and an outage need `loss_via`; an MTU other than 65536 is a network form that only
the block size reproduces and the file carries the label `loopback-only`.

`ready` runs on this host without anything only the owner can set up; a file that needs namespaces, netem, offloads, a
round trip time or socket buffers above `net.core.rmem_max` is `needs_owner_hardware` (and cannot be `ready`, nor the
reverse). `plan.py --dry-run` prints the environment commands of a run (`tools/env`) and the command line of every process;
the plans of every file are checked against the flags of the built programs and against the `--dry-run` of the environment
scripts.

Rows of the matrix that are not a configuration of the library are `out` in `sweeps/matrix.toml` with their reason; the
coverage table `sweeps/COVERAGE.md` is generated (`coverage.py`), so a changed matrix or a file that stops covering a value
fails `--check`.

# Runner

`tools/bench/run.py` runs a sweep end to end: for every run of the plan (`plan.py`, repeat-major) it checks the environment, pins
the processes, attaches the collectors, warms up, measures, drains, tears down, builds the run record and says what the run is
worth. The code is `tools/bench/lib/` (`hostenv.py` the checks, power and CPUs, `procs.py` the children, `execute.py` the
processes and drivers, `runner.py` the run and the flags, `store.py` ids and state, `spread.py` the comparison).

```
python3 tools/bench/run.py reqresp_outstanding_mtu9000 --dry-run --only variant=unoptimized --only value=64 --only repeat=1
python3 tools/bench/run.py reqresp_outstanding_mtu9000 --quick --only value=16,256 --runs-dir /tmp/a    # a short invocation
python3 tools/bench/run.py reqresp_outstanding_mtu9000 --compare /tmp/a/reqresp_outstanding_mtu9000 /tmp/b/reqresp_outstanding_mtu9000
python3 tests/bench/test_runner.py [MDP_PEER TCP_FRAMED UDP_MMSG]     # held by meson test bench_runner
```

`--only variant=A,B value=V,W repeat=N` (repeatable) runs a part; values are written as in the file (`4KiB`, `500ms`) or as numbers.
`--quick` shortens the sweep to 1 s of load (the warm-up, 0.5 s, is inside it) and 1 repeat, the override is in every run (`bench.quick`), a flag
`quick_override` makes the run ineligible, and the run ids differ from the full run's. `--smoke` has the same windows for the tests: every run carries the flag `smoke_override`, is never eligible, and no report counts it, not
even in orientation mode (a quick run is an orientation number). `--parallel N` (N above 1, only with `--quick` or `--smoke`, otherwise exit 2) says that the invocation runs beside N-1 other items, started by the suite under `taskset -c LANE`; the runner chooses its CPUs from the mask it was started with, so it stays in the lane. `--settle NOISE.json` (with `--settle-min N`, default 3) does not take a repeat above the N-th when the counted runs of the repeats before it settle the point against the bound of that file (the suite, section 4): the run is printed as `not taken: settled by ...`, counted in the last line, leaves no folder, and the exit status is that of the runs taken; `--dry-run --settle` says the same from the folders that exist. Nothing is started by `--dry-run`; with `--read-back` it also runs the read-only `check` commands of
`tools/env` and prints `would be REFUSED: <why>` for each run the runner would refuse (never an `up` or a `down`).

## What happens to a run

1. **Refusal first.** A run is refused, with its reason printed and in `status.json`, when: the sweep is `out`; the environment is
   `physical` (the hosts are the owner's); a driver needs one network path per peer (`heterogeneous`); the CPU budget does not
   fit the host; a program is not built; or a `check` command of the plan (`tools/env`) exits non-zero (1 differs) or 3 (state
   not readable). A network row's reason starts `needs owner environment`: the runner never runs `up` or `down` (those are the
   owner's, as root), it only reads, and enters namespaces only as root when the owner has brought them up. The CPU scripts
   (`cpu.sh`, `loopback.sh`) are told `--governor any --profile any --no-ac` (power is a label, below) and `--app-cpu LIST`
   (the pinned CPUs are online); `--require-performance` leaves the power checks as written.
2. **The power state is recorded, never changed.** Unless the host is on mains power, in the `performance` profile, with the
   `performance` governor on the run's CPUs (all read from sysfs; unreadable counts as not), every run is `orientation_only` with the
   reasons in `bench.orientation_reasons`, and the runner prints a banner at the start and the end of the sweep. `--require-performance`
   refuses such runs instead.
3. **Pinning.** The budget (`cores`) is a set of CPUs shared by every process of the run, the same for every variant: one hardware
   thread per physical core, the performance cores of a hybrid processor first, the core of CPU 0 last (`--cpus LIST` overrides).
   Every process is started `setpriv --pdeathsig KILL [ip netns exec NS] taskset -c CPUS PROGRAM ...` in its own session; the
   affinity is read back from `/proc` into `bench.placement`. The runner pins itself outside the set when it can.
4. **Processes.** In plan order (responders first, then the shim, requesters, the large transfer), each on a port the runner
   chose free; the next process starts when the port of the one that others call is bound. `mdp_peer` gets
   `latency_histograms=true` and `recovery_histograms=true` from the plan (the library defaults are off) and `--rss-slack`
   only when it was built with a sanitizer. The baselines are started with `--hold`, so the collectors take their last sample of a
   live process; the collectors are those of `tools/collect` (`perf` only when the sweep lists it); a missing one is reported
   unavailable with its reason, never zero.
5. **Drivers.** `calibrate` (one closed-loop run of the same point and variant, cached; its rate is the 100 % an offered load is a
   percentage of), `restart` (the responder is killed and started again on its port), `outage` on a network (written,
   needs root, not run), `heterogeneous` (refused). On the loopback the library's `--outage`, `--script` and filter flags do what the
   drivers do on a network.
6. **End.** The run ends when every process has exited (or holds); a process that exits with 2 or more, dies by a signal, writes no
   summary or is still running after duration + the grace (`--grace`, 60 s) fails the run. Every child is killed on any error, on
   SIGINT/SIGTERM (exit 130, the run is `incomplete`) and by the kernel when the runner is killed. The environment `check` is
   run again afterwards (`environment_changed`).
7. **Record.** `run_record.py` builds `run.json` and `series.csv` from the peers' files, with verdicts evaluated by `mdp_peer
   --evaluate`; the fingerprint (kernel, CPU model, governor, power, NIC, build flags, commit, **dirty flag**) is read per run;
   `validate_run.py` checks the result; the `bench` section (docs/run-record.md) is added. A run without its record fails.

## The run folder, resume, flags

`runs/<sweep>/<run-id>/` (`runs/` is git-ignored): `status.json` (running, complete, incomplete, failed, refused), `bench.json`
(the `bench` section), `plan.json`, `commands.txt` (every command line, pinning included), `run.json`, `series.csv`, each process's
output files and log. The id is content-addressed (variant, value, repeat, and a hash of sweep, commit plus the uncommitted
changes of a dirty tree, quick override and `--tag`): running a sweep again skips complete runs and redoes refused, failed and
interrupted ones; `--force` runs all again; `--tag NAME` makes a second invocation of the same tree.

Flags (always recorded in `bench.flags`; a run is `eligible` when no flag of a class its sweep requires, `eligibility.require`,
is set): `verdict_failed` (verdicts), `collector_missing` (collectors), `power_state` (governor), `dirty_tree`,
`git_state_unknown` (clean_tree), `build_not_release`, `build_sanitizer`, `build_unknown`, `placement`, `environment_changed`,
`noisy_neighbour` (the other work on the run's CPUs in the half second before the start is above `--noise-limit`, 20 %; the load
average is recorded for information), `quick_override` (environment), `parallel_override` (environment: the invocation was told, by `--parallel N`, that other items of the suite ran beside it on CPUs of their own; the suite's `--jobs` does it, and only with `--quick` or `--smoke`), `smoke_override` (smoke). A dirty tree is flagged in the fingerprint
(`fingerprint.git.dirty`) and in the flags.

**A second build of the same variant.** `--repo DIR` names the checkout the programs were built from: that checkout's commit and
dirty state go into the run ids, the record's fingerprint and the flags, so two builds of `unoptimized` are told apart by their
build id. Give it a clean clone at the commit with the programs it built, and a runs folder per build; the sweep files, the runner
and the collectors stay this tree's, so one harness measures both. `report.py` on each folder and `suite.py compare` on the two
report folders put them side by side (`results/build-pair/neutrality.py` does this with the two builds' runs taken alternately).

```
git clone -q . /tmp/other && git -C /tmp/other checkout -q --detach COMMIT && /tmp/other/tools/bench_build.sh
python3 tools/bench/run.py reqresp_outstanding_mtu9000 --only variant=unoptimized --repo /tmp/other \
    --peer /tmp/other/build/bench-release/src/peer/mdp_peer --build-dir /tmp/other/build/bench-release --runs-dir /tmp/other-runs
```

The original (`result.json`, packets per second, no record) and iperf2 (the pair driver `iperf.py` writes the record) are run too;
the limit: when the runner is killed with SIGKILL during an iperf run the kernel kills `iperf.py` but not the iperf2 programs it
started (SIGINT and SIGTERM kill the whole group).

# Two builds

A change of the library is judged against the build before it: the two are built side by side, shown to behave alike, and
measured alternately in one take. A shape of one internal structure can be tried alone first.

## Builds side by side

```
python3 tools/builds.py make before --mdp REV --bench REV      # clean clones at the revisions, built release under build/sides/before/
python3 tools/builds.py show BUILD_DIR                         # the commits a build folder was built from
python3 tools/builds.py rev NAME mdp|bench                     # a commit of a recorded build
python3 tools/builds.py preload NAME --from BUILD_DIR --lib LIBRARY   # the same build with an allocator in LD_PRELOAD, build/sides/NAME/
python3 tools/builds.py config NAME --from BUILD_DIR --config KEYS    # the same build with library keys added to its peer, build/sides/NAME/
python3 tools/builds.py make NAME --mdp REV --bench REV --mdp-option sender_window=map     # the library built with a Meson option
python3 tools/builds.py make NAME --mdp REV --bench REV --bench-option allocator=tcmalloc  # the peer built with a Meson option of this tree
```

The builds of earlier states that are built again or compared with are recorded by their commits in
[`tools/builds.toml`](../builds.toml) (`tests/test_builds_record.py`). One of them is a commit of this repository with a
committed patch; `make --bench` makes it again when asked for the commit its takes record.

What a side was made with beyond its revisions (`side.json` in its build folder) is part of its name in the pages of the takes.

`make` prints `NAME mdp=<commit> bench=<commit> build=<folder>`. A folder holds `mdp_peer`, `helper_peer` and
`invariance_driver`. `--mutations` builds a deliberately wrong build (switched on by `MDP_MUTATION`). The tool's own
header says what a revision of the library that holds its own peer takes. `preload` copies a build folder and makes its
`mdp_peer` a script that starts the original with LIBRARY preloaded (jemalloc, tcmalloc, mimalloc where installed): the same code
with another allocator, taken as a side with `quick --no-build`; `tests/test_builds_preload.py` holds it. A peer that links its
allocator is a side of `make --bench-option allocator=NAME` (the build option `allocator`, [README](../../README.md), "Build").

## Invariance: does it still do the same?

```
python3 tools/invariance/equal.py TEST_BUILD [--reference BUILD] [--part wire,peer,api] [--no-cross] [--quick] [--test-env NAME=VALUE]
```

The same seeded scenarios on both builds; the exit status is the answer: 0 `invariance: equal`, 1 a difference or a
condition that did not hold (a line `part  scenario  DIFFERS  what`), 2 it could not run. Without `--reference` the build
`invariance` of `tools/builds.toml` is made once under `build/sides/`, in a folder named by the pinned revisions.
No timing is judged.

| Part | Runs | Compared |
| --- | --- | --- |
| `wire` | one sender and one receiver (`tests/helper_peer`) under a datagram tap: alone, beside an idle instance, without retransmission | the data datagrams received: id, flags, size, payload hash |
| `peer` | groups of `mdp_peer`, one-way, request/response, both ways, many to one, one to many, blocks, and seeded loss, duplication, reordering and corruption; both ends of one build and, unless `--no-cross` (a change of the wire), one of each | per peer: exit status, every verdict, counts of messages and bytes, the digests of the delivered sets |
| `api` | `invariance_driver`: two contexts through seeded filters, held to `tests/oracle/oracle.h` of the library; restarts of the receiver, stops under load | per scenario: counts and digest of what was delivered, outcomes, restarts |

`tests/invariance/test_equal.py` holds that a build equals itself and, on a mutation build, that a switched-on mutation is
told apart.

## The interleaved A/B take

```
python3 tools/bench/run.py msgsize_iops reqresp_outstanding_mtu9000 --ab BUILD_A BUILD_B --runs-dir runs/ab-NAME --only value=64B,1KiB,16,1024
python3 tools/bench/report.py --ab runs/ab-NAME --orientation --out runs/ab-NAME/ab.md
```

Only the library's variant of a sweep is taken. Every (point, repeat) is run on both builds back to back, the order
flipping with the repeat plus the number of the point; a calibration of an offered load is taken on A and used for both;
all repeats are taken. `ab.json` in the directory records the two builds, the command, and for every invocation the host
state (AC, platform profile, governor, load) before and after and the pairs with their order; a complete pair is skipped,
an incomplete one is taken again as a pair. `--no-build` takes the folders as they are.

The page: per point and metric the median of B's counted runs over A's, the least and largest ratio within a pair, the
noise bound of `results/noise.json` (a round-trip percentile not less than 12.5 %, the width of a histogram bucket) and
`within`, `better` or `worse`; a change is also said to be beyond the keep threshold or not: the bound, and twice the
bound while any run is orientation only. Then the runs left out, and verdicts that failed on one side only. Without
`--orientation` orientation-only runs are in no median. Exit status: 0 the primary metric of every point is within its
bound; 1 one is outside; 2 not an A/B directory, damaged, or a point without a counted run on a side.

## The quick set

`./run_benchmarks.sh quick BUILD [BUILD_B] [--rounds N]`: eleven points of existing sweeps (and one that `--only` names), each with a short window of its own, one pass of one
build or the two builds interleaved point by point. The points, their windows, the reductions against their sweeps and a worked
example are in [../../docs/quick-set.md](../../docs/quick-set.md); the set is `tools/bench/quick.toml`, the keep thresholds
`tools/bench/quick_thresholds.toml`, the code `tools/bench/lib/quickset.py`. Orientation only, never results; it is a second reading of
the same runner, not a second way to run the suite.

## Several builds in one take

`chain.py` takes points of the quick sets on any number of build folders, one after another inside every point, the order turned at
each point and reversed in every second round: what `quick` does for two. It is for reading a line of builds (one revision after
another) or one build at several settings, where two at a time would put much time between the first and the last.

```
tools/bench/chain.py take --out runs/chain --rounds 3 --set tools/bench/quick.toml:rr-64,loss-1 old=BUILD new=BUILD
tools/bench/chain.py summary runs/chain --out chain.json
```

A build of an older tree writes documents this tree's tools do not read: in `quick` and here its run records are built and validated by the `run_record`
and the schema of the source tree its folder was built from (`lib/older.py`); the processes, the window, the collectors and the bench
section are this tree's for every build. The summary has one entry a run (rate, CPU a unit, round-trip percentiles, the peak resident
memory of all processes), and a run that does not count stays in it with its reason.

A summary can be taken again: every build of it is made at its recorded revisions, options and keys, the recorded `take` commands run
into a new folder, and the file is written back. On mains power, with nothing else running:

```
tools/bench/chain.py again results/cumulative/headline-1k.json
```

## Microbenchmarks

One executable per area of the library's internals in `<build>/tools/microbench/`, every candidate shape of an area
behind one interface, fed with traces of the datagrams of benchmark points:

| Area | Operations | Reference (the shape the library has) |
| --- | --- | --- |
| `lookup` | message id to record, sender side | `std::map` per peer |
| `peers` | address to peer | `std::map` by address |
| `confirm` | which ids and blocks were received | `std::set` of ids, `std::map` of partial messages |
| `queue` | deadlines of retransmission | `std::set` of (due, id) |
| `window` | the receiver window as a whole: ids accepted, entries due, watermarks | `std::map` of ids and `std::set` of (due, id); the other candidate is the library's own window (`library`) |
| `alloc` | storage of a payload | a shared `mdp::buffer` from the heap |
| `copy` | header and block of a datagram | copied into a send slot |
| `sync` | counters and clock reads of a datagram | ten atomic additions and a clock read each |

```
<build>/tools/microbench/lookup --list                       # the candidates, the reference first
<build>/tools/microbench/lookup --check                      # every candidate on every input: the reference's answer
<build>/tools/microbench/lookup --candidate id_slots --repeat 5 --json /tmp/lookup.json
python3 tools/microbench/record.py reqresp_loss 1 --role req --peer <mdp_peer>        # records one input again
```

A candidate's **answer** is a digest of everything its operations returned; no number is printed for a candidate whose
answer differs from the reference's. A record names the input, the operations, nanoseconds per operation (median, least,
largest of the repeats), allocations per operation (exact: the executables count), and the power state; **a microbenchmark
number is not an end-to-end effect**. The inputs, `tools/microbench/inputs/`, name the sweep point, the role of the traced
process and the build in their header; the format is in `tools/microbench/harness.h`. A new candidate is a function and a
line in its area's file.

`<build>/tools/microbench/handoff` is not an area: it measures what handing work from one thread to another costs, on its own
threads and sockets, and touches no library code. Modes: `ring` (a single-producer single-consumer ring of batches of 4 KiB slots, by
batch size), `paced` (a batch every N microseconds, so the consumer sleeps and the wake-up shows), `drain` (a sender thread offers
datagrams to a UDP socket on the loopback; one thread drains with `recvmmsg` and handles, or a drain thread and a handler thread with a
ring between them; `--work-ns 0 --copy 0` is a receive-only loop). `handoff --check` is the answer: every batch and every datagram
arrives once and in order. Output is one JSON record per run with the power state; orientation only.

```
<build>/tools/microbench/handoff ring  --batch 16 --fill full --touch full --cpus 2,4 --seconds 2
<build>/tools/microbench/handoff paced --batch 1 --period-us 100 --wait sleep --spin-us 0 --cpus 2,4
<build>/tools/microbench/handoff drain --layout two --rate 190000 --work-ns 550 --cpus 2,4,6 --seconds 3
```

# Report

`tools/bench/report.py RUNS_DIR --out DIR` turns the raw runs of the runner (`runs/<sweep>/<run-id>/`, git-ignored) into tables and
plots that are committed. The code is `tools/bench/lib/` (`aggregate.py` reads the runs and says what each is worth, `render.py`
the tables, `plots.py` the plots).

```
python3 tools/bench/report.py runs --out results                       # results: only runs that count
python3 tools/bench/report.py runs --out /tmp/res --orientation        # runs taken off the performance host, labelled
python3 tools/bench/report.py runs --out results --check               # nothing written; fails when results/ is not what these runs give
python3 tests/bench/test_report.py                                     # one of the tests; fixtures in tests/bench/fixtures/
```

Per sweep, under `--out`: `<sweep>.md` (the page), `<sweep>.csv` (one row per point), `<sweep>.runs.csv` (one row per run folder),
`<sweep>.compare.csv`, `plots/<sweep>.<kind>.plot.json` and `.svg`; `class-<class>.md` (the sweeps of one class), `README.md` (the
index and the rules), `report-files.txt` (what this report wrote: a file of an earlier report that is no longer written is
removed). The first block of every page is the environment fingerprint of the runs in its numbers.

* **A point** is a variant at a value of the varied parameter: median, smallest and largest, quartiles (linear interpolation) and
  the spread by the sweep's own `[spread]` statistic over the repeats that count; the row carries the repeat count, the commit,
  the sweep file, the fingerprint summary and `eligible` (yes only for a result).
* **What counts.** A run is in the numbers when it has no flag and no failed verdict. The sweep's `eligibility.require` decides
  what the runner calls eligible; the report is stricter: a dirty tree, a noisy neighbour, a build that is not release and every
  other flag leave the run out. A run taken off mains power or outside the performance profile (`power_state`) or with `--quick`
  (`quick_override`) is left out too, unless `--orientation` is given: then these two flags are let in, the point says
  `orientation only`, and every page, table and picture that holds such a run says so. The original has no record and is never in a median.
* **Nothing is dropped silently.** A run left out is listed with its reasons on the sweep's page and in `runs.csv`; a run that was
  refused, failed or interrupted is listed with the reason of its status; a run complete in its status whose record is missing,
  unreadable or lacks a field the report reads is listed as damaged on the index and on the sweep's page, written to standard error,
  and makes the exit status 1.
* **Metrics** of a run: throughput is the sum of the load sources' `msgs_per_s` (and `payload_gbytes_per_s`; the background
  `xfer` is not a load source); round-trip percentiles are the worst load source's, absent where no round trip was measured; CPU is the
  user plus system time of every process but `xfer`, per request sent (`reqresp`) or per message sent, and per payload byte the load
  sources sent. The primary metric of a class is `messages_per_s` (`reqresp`, `iops`) or `payload_gbytes_per_s` (`bulk`).
* **Comparison.** Every variant against a reference (`unoptimized`, else `original`, else `tcp_framed`, or `--reference`): the ratio of
  the medians of the primary metric and the spread of each side; a ratio within the noise bound of 1 is printed "within noise". The bound
  is the measured one of `noise.json` (below): the bound of the sweep's class, or the larger bound of a point that the file lists as
  noisier than its class, on either side of the comparison; `--noise FILE` names another file (default: `noise.json` under `--out`),
  `--noise-bound PERCENT` overrides it for every sweep, and without a file the bound is the sweep's own spread limit (the page says
  which). A file that is not valid is a usage error, never a default. Each row of `<sweep>.compare.csv` carries its bound and where it
  came from.
* **Classes.** `reqresp`, `iops` and `bulk` have separate pages, separate primary metrics and separate plots: one plot is one sweep
  and a sweep has one class.
* **Plots**, one set per sweep: `throughput` against the parameter, `latency` (round-trip p50, p99, p99.9 against throughput, points
  labelled by the parameter), `cpu`, and where the parameter is `loss` the throughput kept (percent of the lowest-loss point), where it
  is `rtt` the measured round trip against the one set. A plot is a source (`<sweep>.<kind>.plot.json`: everything the picture draws)
  and a picture (`.svg`, rendered by matplotlib, pinned in `tools/requirements.txt`) whose second line is the comment
  `source: NAME sha256 HASH ; renderer matplotlib VERSION`. The rendering has no date, a fixed id salt and text kept as text. `--check`
  compares the pictures byte for byte; with another matplotlib than the pinned one it fails saying so, and without matplotlib it
  compares each picture's stamp with the hash of its source and says that it could not draw.

The committed example, `tests/bench/fixtures/`, is made up: `make_report_fixtures.py` writes synthetic run folders (a seeded
generator; every record says "not a measurement") with each case on purpose, `results/` beside them is the report of them
(`--orientation`), and both are checked by the generators' `--check` (`tools/check_generators.sh`).

# Noise bound and ceilings

`tools/bench/noise.py` turns repeated runs into the file the report reads (`results/noise.json`), `tools/bench/ceilings.py` prints the
raw-transport ceilings and the runner's calibrated reference rates of the runs. The method is in the first lines of each program and in
`noise.json` itself.

```
python3 tools/bench/noise.py TAKE_A TAKE_B --confirm TAKE_C --state TEXT --source TEXT --out results/noise.json    # TAKE: a runs folder of one invocation
python3 tools/bench/noise.py TAKE_A TAKE_B --confirm TAKE_C --state TEXT --source TEXT --out results/noise.json --check   # derived again, byte for byte
python3 tools/bench/ceilings.py runs msgsize_iops cores_iops --variants tcp_framed,udp_mmsg,iperf_tcp,iperf_udp   # ceilings, iperf2 included
python3 tools/bench/ceilings.py runs reqresp_offered_load offered_load_iops --calibration                          # the calibrate driver's references
python3 tests/bench/test_noise.py                       # one of the tests: known spreads and drifts, the confirming take, the file's refusals
```

The bound of a class is the larger of the 95th percentiles (nearest rank) of its points' spreads (range / median of the repeats of one
take) and of the drifts of their medians between takes, rounded up to a whole percent; a point above it is listed with its own bound;
a confirming take that is not in the bound is held to it. `ceilings.py` reads runs the report leaves out (iperf2's flags) and none with
another flag or a failed verdict.

# Scalability readings

`tools/bench/scaling.py` reads the scalability sweeps' runs (`peers_iops`, `reqresp_incast`, `reqresp_topology`, `topology_iops`, `cores_iops`, `reqresp_cores`): per point the achieved rate, the sources' sharing (jain index),
the CPU per message, the utilization of every thread of every process (collectors' per-thread CPU over the observation) and of the CPU budget, and the first saturated resource (the highest of them at or above 0.85, else "none" with the
highest named); `--state` gives the peer table and confirmation state of the responders. A point is a variant at a value **in one power state**: runs under different profiles are separate rows, never pooled.
`tools/bench/eviction_probe.py` counts what a responder's peer table does when its peers fall silent (a probe, not a measurement; the key is shortened). The method is in the first lines of each program.

```
python3 tools/bench/scaling.py runs reqresp_incast                      # the scaling curve and the first saturated resource per point
python3 tools/bench/scaling.py runs reqresp_incast --state              # peer table and confirmation state
python3 tools/bench/eviction_probe.py --peers 1,8,64                    # evictions after the sources end (about a minute)
python3 tests/bench/test_scaling_tools.py                               # one of the tests: synthetic records worked out by hand
```

# Recovery readings

`tools/bench/recovery.py` reads the recovery sweeps' runs (`reqresp_recovery_burst`, `reqresp_outage`, `reqresp_duplication`, `reqresp_reordering`, `reqresp_peer_restart`, `peer_restart_oneway`, `reqresp_hold_message`) from the requester's own series (one sample about every 100 ms):
the baseline rate, the lowest sample over it, the time below half of it, the longest quiet stretch and where it ends, the library's `request_recovery_ms`, and the time a retransmission timer that waits `packet_retransmission_timeout` and doubles says it should take
(a burst of B datagrams with W requests open, an outage of T, a held request of T). Duplication and reordering: the rate against the clean point, what the filter did and what the receiver made of it. A restart run reads the loop after the responder was started
again (back at a tenth of its baseline rate or "not within the run") and the requests the restart ended; such a run fails some verdicts by construction and is read with them listed. A point is a variant at a value **in one power state**, as in `scaling.py`.
The burst of `burst_drop` starts at the 100000th data datagram of the requester (`BURST_AT` in `plan.py`: a few seconds in at 30 thousand requests per second, after the warm-up). The held request of `hold` is the first request that begins
one second after the warm-up (`tools/udp_shim.py --hold-after S --hold-for T`; the hold reads the library's wire format, the shim's trace and strip options the original's).

```
python3 tools/bench/recovery.py runs reqresp_recovery_burst reqresp_outage       # stall, recovery and the timer's expectation per point
python3 tools/bench/recovery.py runs reqresp_duplication reqresp_reordering      # rate against the clean point, duplicates absorbed
python3 tools/bench/recovery.py runs reqresp_peer_restart peer_restart_oneway    # the loop after the responder is started again
python3 tests/bench/test_recovery_tools.py                                       # one of the tests: series and records worked out by hand
```

# Validation of the harness

Known-answer checks that the harness measures what it claims, in `tools/bench/validate/`. They run by name, never among the tests:
they read the clock.

```
python3 tools/bench/validate/validate.py calibrate   # a responder of known cost (tcp_framed --work-ns): the cost per request is recovered, the CPU equals /proc
python3 tools/bench/validate/validate.py loss        # library filter and udp_shim at 1, 5 and 20 % read back within a binomial bound; the shim's drops replay from its seed
python3 tools/bench/validate/validate.py placement   # Cpus_allowed_list and the CPUs the threads ran on, from /proc, are the sweep's budget; runs that cannot be placed are refused
python3 tools/bench/validate/validate.py warmup      # removing the warm-up changes the number only for a source with a ramp
python3 tools/bench/validate/validate.py repro       # two invocations of an iops sweep and of a loss row agree within the sweep's spread; the noise floor
python3 tools/bench/validate/validate.py netem        # the root-only netem read-back: its dry run
python3 tools/bench/validate/netem_readback.py --dry-run   # the commands the owner runs as root (needs tools/env/netns.sh up); no --dry-run: runs them
python3 tests/bench/test_validate.py                  # the deterministic part: one of the tests
```

`--work-ns N` (and `--work-initial-ns N --work-initial-for T`, a ramp) of `tcp_framed` and `udp_mmsg`: a responder spends N ns of its
thread's CPU clock on every request before it answers, and records how many requests it worked on and what the clock says it spent
(`work_*` in `library_config`). The harness has no sweep parameter for it: the checks put a generated `tcp_framed` that adds the
flag to the responder where the runner looks for the programs (`run.py --bench-dir`). `Watch` (`tools/bench/validate/vlib.py`) reads
`/proc` of the processes of a run by itself, apart from the runner and the collectors. Every number of a check is labelled
`ORIENTATION ONLY` unless the host is on mains power in the `performance` platform profile with the `performance` governor, as the runner reads it.

## Inventory

| Entry | What it is |
| --- | --- |
| `run.py` | runs a sweep and writes a folder for every run |
| `sweep.py` | parses and validates sweep files; the variants |
| `plan.py` | expands sweep files into run plans |
| `sweeps/` | the sweep files |
| `lib/` | the code behind the runner, the suite and the reports |
| `validate/` | known-answer checks of the harness |
| `suite.py` | the benchmark suite (`./run_benchmarks.sh`) |
| `suite.toml` | the suite's manifest: what it measures and derives, in order |
| `suite_cost.py` | what a run of the suite costs and the bound of a pass |
| `coverage.py` | the benchmark plan's matrix against the committed sweep files |
| `report.py` | raw runs to committed tables and plots |
| `issues.toml` | the register of known issues |
| `noise.py` | the noise bound from repeated takes |
| `chain.py` | points of the quick set on several builds, interleaved in one take |
| `quick.toml` | the points of the quick set |
| `quick_1k.toml` | its points at 1 KiB with 1 KiB blocks |
| `quick_batch.toml` | one point through the single-message and the batch calls |
| `quick_datagram_sizes.toml` | points at 1 KiB and 8 KiB datagrams |
| `quick_large.toml` | large messages through the calls |
| `quick_peers_long.toml` | `peers-16` with a 30 s window |
| `quick_thresholds.toml` | keep thresholds of the quick set |
| `quick_thresholds_datagram_sizes.toml` | keep thresholds of the datagram-size points |
| `operating_point.py` | where a quick-set point sits for the two builds of a take |
| `ladder.py` | the ladder of raw limits and the A/B of two settings of a raw program |
| `ladder_levels.py` | the levels of the ladder at 1 KiB and the library's rows |
| `ladder_memory.py` | the memory rung of the ladder |
| `ladder_examples.py` | the library's example programs, measured for the ladder |
| `ladder_competitors.py` | the library against the baseline programs in one take |
| `ladder_cumulative.py` | the one-way 1 KiB rate through four pairs of calls at several revisions |
| `ladder_audit.toml` | the techniques of the raw programs, one row each |
| `ladder_audit_competitors.toml` | the techniques of the baselines, one row each |
| `baseline.py` | one run of a baseline pair written as a run record |
| `iperf.py` | iperf2 as a baseline |
| `tcp_framed.cc` | baseline: length-prefixed messages over TCP |
| `udp_mmsg.cc` | baseline: raw UDP with `sendmmsg`/`recvmmsg`, no reliability |
| `sctp_msg.cc` | baseline: messages over SCTP |
| `bench_common.cc` `bench_common.h` | what the baselines share: flags, accounting, verification |
| `stats_fields.h` | generated statistics fields of the baselines |
| `schema_defaults.py` | the empty document of a generated schema |
| `raw_mem.cc` | raw program: memory bandwidth |
| `raw_mmsg.cc` | raw program: UDP over the loopback |
| `raw_tcp.cc` | raw program: TCP without framing |
| `raw_sctp.cc` | raw program: SCTP |
| `raw_common.h` | what the raw programs share |
| `delivery_ledger.h` | which message ids arrived: exactly-once accounting of `raw_mdp` and `mdp_calls` |
| `meson.build` | builds the baseline and raw programs |
| `ceilings.py` | reader: raw transport ceilings of runs |
| `extras.py` | reader: figures the report's tables do not carry |
| `overload.py` | reader: what an offered load did |
| `scaling.py` | reader: how rate and CPU scale |
| `recovery.py` | reader: the loop in time after loss, against the timer |
| `stalls.py` | reader: how the request/response loop moves in time |
| `unfinished.py` | reader: the runs that did not end |
| `mixed_sizes.py` | small and large requests in the same queues |
| `instances.py` | several independent pairs at once |
| `eviction_probe.py` | what a responder's peer table does when peers fall silent |
