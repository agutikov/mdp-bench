# What the tests read of mdp: its source tree (shared test headers, the schema of the statistics, the library's own
# headers for the one test that measures a structure of it) and its public headers and library.
mdp_tests_dep = declare_dependency(compile_args : ['-I' + mdp_source / 'tests'])
mdp_internal_dep = declare_dependency(compile_args : ['-I' + mdp_source / 'src' / 'mdp'])
tests_inc = include_directories('.', '../src/peer')
stats_schema = mdp_source / 'docs' / 'stats-schema.json'

# every test script finds the library the same way (tools/mdp_tree.py)
test_env = environment()
test_env.set('MDP_SOURCE', mdp_source)
if mdp_build != ''
    test_env.set('MDP_BUILD', mdp_build)
endif
add_test_setup('default', env : test_env, is_default : true)

# Peer used by the invariance harness (see tools/invariance/run.py).
helper_peer = executable('helper_peer', 'helper_peer.cc',
    include_directories : tests_inc,
    cpp_args : werror_args,
    dependencies : external_deps + [mdp_dep, mdp_tests_dep])

# The seeded scenarios of the invariance command (tools/invariance/equal.py), run by it on two builds.
invariance_driver = executable('invariance_driver', '../tools/invariance/driver.cc',
    include_directories : tests_inc,
    cpp_args : werror_args,
    dependencies : external_deps + [mdp_dep, mdp_tests_dep])

# The meson option allocator: it is the one the calls of malloc and free of these programs go to. A sanitizer defines them itself.
if get_option('b_sanitize') == 'none'
    test('allocator', python, timeout : 120,
        args : [files('test_allocator.py'), get_option('allocator'), mdp_peer_exe, helper_peer, invariance_driver],
        depends : [mdp_peer_exe, helper_peer, invariance_driver])
endif

# That command: how it reads and compares, and a build against itself over a part of its scenarios.
test('invariance_equal', python, timeout : 600,
    args : [files('invariance/test_equal.py'), meson.project_build_root()],
    depends : [mdp_peer_exe, helper_peer, invariance_driver])

# The microbenchmarks (tools/microbench): their common part, and every area on its committed inputs, answers and counts.
test('microbench_harness', executable('test_microbench_harness', 'microbench/test_harness.cc',
    cpp_args : werror_args, dependencies : [microbench_dep, mdp_tests_dep]))
test('microbench', python, timeout : 900,
    args : [files('microbench/test_microbench.py'), meson.project_build_root()],
    depends : [mdp_peer_exe] + microbench_exes)

# What a confirmation entry costs in memory, the number the bounded-memory verdict of mdp_peer explains the receiver's
# memory with (this executable replaces operator new with a counting one).
test('confirmation_cost', executable('test_confirmation_cost', 'test_confirmation_cost.cc',
        include_directories : tests_inc,
        cpp_args : werror_args,
        dependencies : external_deps + [mdp_dep, mdp_tests_dep, mdp_internal_dep, peer_common_dep]),
    timeout : 60)

# mdp_peer: its pieces, and its scenarios on loopback (run_peer_tests.py runs
# processes and checks their JSON and CSV against the generated schemas).
peer_units = executable('test_peer_units', 'peer/test_peer_units.cc',
    include_directories : tests_inc,
    cpp_args : werror_args,
    link_with : [peer_core],
    dependencies : external_deps + [mdp_dep, mdp_tests_dep])
test('peer_units', peer_units, timeout : 60)
# The run-level verdicts: every rule, the memory and clock series, the JSON round trip, and the receiver's accounting
# against the oracle.
test('verdicts', executable('test_verdicts', 'peer/test_verdicts.cc',
        include_directories : tests_inc,
        cpp_args : werror_args,
        link_with : [peer_core],
        dependencies : external_deps + [mdp_dep, mdp_tests_dep]),
    timeout : 120)
test('peer', find_program('python3'), timeout : 900,
    args : [files('peer/run_peer_tests.py'), mdp_peer_exe,
            files('../docs/peer-summary-schema.json'), stats_schema],
    depends : [mdp_peer_exe])

# The baselines of tools/bench (udp_mmsg, tcp_framed, sctp_msg, iperf2): both profiles, one-way and request/response, every
# flag, a corrupted byte caught, the run record of each, the iperf2 parser and its absence. Counts and verdicts only, no timing.
test('bench', find_program('python3'), timeout : 600,
    args : [files('bench/run_bench_tests.py'), udp_mmsg_exe, tcp_framed_exe, mdp_peer_exe, sctp_msg_exe],
    depends : [udp_mmsg_exe, tcp_framed_exe, sctp_msg_exe, mdp_peer_exe])

# The raw programs of tools/bench (raw_mem, raw_mmsg, raw_tcp, raw_sctp): their counters on counted runs, the worked examples of docs/raw-programs.md, the
# roles, sockets and probes, the refusals. Counts only, no timing.
test('raw_programs', find_program('python3'), timeout : 300,
    args : [files('bench/test_raw.py'), raw_mem_exe, raw_mmsg_exe, raw_tcp_exe, raw_sctp_exe],
    depends : [raw_mem_exe, raw_mmsg_exe, raw_tcp_exe, raw_sctp_exe])

# The accounting by which raw_mdp and mdp_calls say that every message arrived exactly once, and raw_mdp itself on counted
# runs over its forms, its switches and injected loss. No timing is read.
test('delivery_ledger', executable('test_delivery_ledger', 'test_delivery_ledger.cc',
    include_directories : include_directories('../tools/bench'), cpp_args : werror_args), timeout : 60)
if is_variable('raw_mdp_exe')
    test('raw_mdp', find_program('python3'), timeout : 600,
        args : [files('bench/test_raw_mdp.py'), raw_mdp_exe], depends : [raw_mdp_exe])
endif
# mdp_calls: every message once on counted runs, and every member function of mdp::context measured by it.
test('mdp_calls', find_program('python3'), timeout : 600,
    args : [files('bench/test_mdp_calls.py'), mdp_calls_exe], depends : [mdp_calls_exe])

# The ladder's tool (tools/bench/ladder.py) and the table of its audit: the pairs and their spread, the verdict, the take thrown away when mains power
# goes offline, the table's rows. No measurement.
test('ladder', find_program('python3'), timeout : 120, args : [files('bench/test_ladder.py')])

# The memory rung of the ladder (tools/bench/ladder_memory.py): its list of cells and their placement, that raw_mem accepts every command, the take over a stand-in program. No measurement.
test('ladder_memory', find_program('python3'), timeout : 120, args : [files('bench/test_ladder_memory.py'), raw_mem_exe], depends : [raw_mem_exe])

# The examples' part of the ladder (tools/bench/ladder_examples.py): the report of the blockfile client, the CPU window, the file kept in memory. No measurement.
test('ladder_examples', find_program('python3'), timeout : 60, args : [files('bench/test_ladder_examples.py')])

# The pages of tools/results over inputs of known numbers: which rows a table takes, what makes a take incomplete. No measurement.
test('result_pages', find_program('python3'), timeout : 120, args : [files('results/test_pages.py')])

# The interleaved take of several builds (tools/bench/chain.py): its order, its points, its summary, the tools a build of an older tree is judged by. No measurement.
test('chain', find_program('python3'), timeout : 60, args : [files('bench/test_chain.py')])

# The benchmark runner (tools/bench/run.py): orchestration with a stand-in peer of known behaviour (order, pinning, refusals, power
# state, dirty flag, cleanup, resume) and a tiny loopback run of each program whose record is validated. Structure only.
test('bench_runner', find_program('python3'), timeout : 600,
    args : [files('bench/test_runner.py'), mdp_peer_exe, tcp_framed_exe, udp_mmsg_exe],
    depends : [udp_mmsg_exe, tcp_framed_exe, mdp_peer_exe])

# The interleaved A/B take of two builds (run.py --ab) and its report: orchestration with the stand-in peer in two made-up
# builds, the report on synthetic records, a quick take of this build against itself. Order, counts and bytes only.
test('bench_ab', python, timeout : 600,
    args : [files('bench/test_ab.py'), mdp_peer_exe],
    depends : [mdp_peer_exe])

# The quick set (tools/bench/quick.toml, `run_benchmarks.sh quick`): the points against their sweeps, the bound of a pass against its budget,
# the report on synthetic records, the thresholds, the order of the pairs, a take of two points of this build against itself. Structure only.
test('bench_quick', python, timeout : 600,
    args : [files('bench/test_quick.py'), mdp_peer_exe],
    depends : [mdp_peer_exe])

# The profile tools (tools/profile): the flame graph's stamp and byte-for-byte rendering, perf script text read into stacks, the
# per-thread arithmetic, the configurations against the sweeps, a battery or low-power host setting a job aside, and one real
# configuration with short windows (files left, command line kept; not with a sanitizer build). Counts and files only.
test('profile_tools', find_program('python3'), timeout : 300,
    args : [files('profile/test_profile_tools.py'), mdp_peer_exe],
    depends : [mdp_peer_exe])

# The loss matrix at the peer with 3000 messages and 12 seeds: meson test -C build --suite heavy
test('peer_loss_heavy', find_program('python3'), timeout : 3600, suite : ['heavy'],
    args : [files('peer/run_peer_tests.py'), mdp_peer_exe,
            files('../docs/peer-summary-schema.json'), stats_schema, '--only', 'loss_matrix_heavy'],
    depends : [mdp_peer_exe])

# A build folder with an allocator preloaded (tools/builds.py preload): a stand-in peer, nothing compiled.
test('builds_record', python, timeout : 120,
    args : [files('test_builds_record.py')])
test('builds_preload', python, timeout : 120,
    args : [files('test_builds_preload.py')])
test('builds_config', python, timeout : 120,
    args : [files('test_builds_config.py')])

# The operating-point table of a take (tools/bench/operating_point.py): the medians read from synthetic run folders.
test('operating_point', python, timeout : 120,
    args : [files('test_operating_point.py')])

# Builds of clean clones side by side (tools/builds.py): compiles both trees.
test('builds_heavy', python, timeout : 3600, suite : ['heavy'],
    args : [files('test_builds.py')])

# A one-way flood of 64-byte messages: the receiver's memory verdict passes: meson test -C build --suite heavy
test('peer_flood_heavy', find_program('python3'), timeout : 3600, suite : ['heavy'],
    args : [files('peer/run_peer_tests.py'), mdp_peer_exe,
            files('../docs/peer-summary-schema.json'), stats_schema, '--only', 'oneway_flood_memory'],
    depends : [mdp_peer_exe])

# Metric catalogue (docs/metrics/): the invariant checks. metrics_selftest breaks counters of
# recorded runs and demands that every check notices; metrics_runs applies the checks to fresh
# loopback runs of mdp_peer; metrics_histogram holds the percentile estimate against an exact
# reference.
test('metrics_selftest', find_program('python3'), timeout : 120,
    args : [files('metrics/selftest.py')])
# -Dcount_allocs=true: a preloadable operator new that counts (tests/count_new.h), for the allocation collector.
# Nothing in the library or in a release build refers to it.
count_allocs_args = []
if get_option('count_allocs')
    count_allocs_lib = shared_library('mdp_count_allocs', 'collect/count_allocs_preload.cc',
        cpp_args : werror_args,
        dependencies : mdp_tests_dep)
    count_allocs_args = ['--alloc-lib', count_allocs_lib]
endif
test('metrics_runs', find_program('python3'), timeout : 600,
    args : [files('metrics/run_metrics.py'), mdp_peer_exe] + count_allocs_args,
    depends : [mdp_peer_exe])
test('metrics_histogram', executable('test_histogram_reference', 'metrics/test_histogram_reference.cc',
        include_directories : tests_inc,
        cpp_args : werror_args,
        link_with : [peer_core],
        dependencies : external_deps + [mdp_dep, mdp_tests_dep]),
    timeout : 120)

# Collectors of tools/collect: per-thread CPU against a pinned busy thread, kernel counters against a socket overrun,
# the fingerprint, the derived figures, and a real pair of mdp_peer on loopback. collect_allocs runs only in a
# -Dcount_allocs=true build.
collect_python = find_program('python3')
foreach t : ['threads', 'kernel', 'fingerprint', 'figures']
    test('collect_' + t, collect_python, timeout : 120,
        args : [files('collect/test_' + t + '.py')])
endforeach
test('collect_pair', collect_python, timeout : 300,
    args : [files('collect/test_pair.py'), mdp_peer_exe],
    depends : [mdp_peer_exe])
if get_option('count_allocs')
    test('collect_allocs', collect_python, timeout : 300,
        args : [files('collect/test_allocs.py'), mdp_peer_exe, count_allocs_lib],
        depends : [mdp_peer_exe])
endif

# The run record (run.json and series.csv): the committed example of a real run validates, every kind of damage fails, the
# generated field documentation holds what its sources say. The scenarios of the `peer` test put their runs through the same
# validator.
test('run_schema', find_program('python3'), timeout : 120,
    args : [files('run/test_validate_run.py')])
test('previous_layout', find_program('python3'), timeout : 60,
    args : [files('run/test_previous_layout.py')])

# The verdicts on recorded runs and on those runs changed in the ways a defect would change them (slower, a clock step, a
# series cut short, a limit broken); tools/verify_run.py on files. No timing is asserted.
test('verdict_fixtures', find_program('python3'), timeout : 120,
    args : [files('mutation/check_fixtures.py'), mdp_peer_exe],
    depends : [mdp_peer_exe])

# -Dmutations=true: each mutation of the library and of mdp_peer is caught by the verdict meant for it, and the run is
# ineligible for goodput claims (tests/mutation/run_mutations.py). The default build has no mutation to run.
if get_option('mutations')
    test('mutation', find_program('python3'), timeout : 900,
        args : [files('mutation/run_mutations.py'), mdp_peer_exe],
        depends : [mdp_peer_exe], suite : ['mutation'])
    # and the invariance command tells a build with a mutation switched on apart from itself
    test('mutation_invariance', python, timeout : 900,
        args : [files('invariance/test_equal.py'), meson.project_build_root(), '--mutations'],
        depends : [mdp_peer_exe, helper_peer, invariance_driver], suite : ['mutation'])
endif

# Tools and sweeps: counts, verdicts and text only, nothing reads a clock.
python = find_program('python3')
foreach t : [
    # sweep files: parser rejections, every file expands to run plans, plans against the programs' flags and the environment
    # scripts' --dry-run, every row of the matrix covered or out
    'sweep',
    # the report: statistics by hand, every exclusion reason, orientation labels, damaged records, byte-identical reruns
    'report',
    # the noise bound, the calibration and ceiling tables, the extra runs
    'noise',
    # the readers of the loss, overload, scaling and recovery runs, each on synthetic records by hand
    'loss_tools', 'overload_tools', 'scaling_tools', 'recovery_tools',
    # harness validation, the deterministic part only: the runs that read the clock are by name (tools/bench/validate)
    'validate', 'baseline_builds',
    # the suite: its manifest and the states of its items, collection, report and compare, the guide's marked commands
    'suite_manifest', 'suite', 'suite_report', 'suite_guide',
    # what shortens a full pass: the stop rule, the runs the report never reads, the budget
    'suite_settle',
    ]
    test(t, python, timeout : 900, args : [files('bench/test_' + t + '.py')])
endforeach

# the environment scripts (tools/env): bash -n, shellcheck (loud skip when absent), --dry-run listings against goldens
test('env_scripts', python, timeout : 300, args : [files('env/test_env_scripts.py')])
# the userspace loss shim: drop probability 0 changes nothing
test('udp_shim', python, timeout : 300, args : [files('../tools/udp_shim.py'), '--selftest'])
# the baselines use nothing of the library
test('baselines_independent', find_program('bash'), timeout : 120,
    args : [files('../tools/check_baselines.sh'), meson.project_build_root()])

# every generated file is what its inputs give: tools/generators.list, one command per line
test('generators', find_program('bash'), timeout : 900,
    args : [files('../tools/check_generators.sh')])
