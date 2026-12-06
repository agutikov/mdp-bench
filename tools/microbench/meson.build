# Microbenchmarks (harness.h): one executable per area, every candidate of an area fed with traces recorded from runs of
# mdp_peer (record.py) and held to the answer of the area's reference. Not benchmarks of the suite: what they print is
# never an end-to-end effect.
microbench_harness = static_library('microbench_harness', 'harness.cc',
    cpp_args : werror_args + ['-DMICROBENCH_INPUTS="' + meson.current_source_dir() / 'inputs' + '"'],
    dependencies : [thread_dep])
microbench_dep = declare_dependency(link_with : microbench_harness,
    include_directories : include_directories('.', '../../src/peer'),
    dependencies : [mdp_headers_dep, thread_dep])

microbench_exes = []
foreach area : ['lookup', 'peers', 'confirm', 'queue', 'alloc', 'copy', 'sync']
    microbench_exes += executable(area, area + '.cc',
        cpp_args : werror_args,
        dependencies : [microbench_dep])
endforeach

# The probes of what a handoff between threads costs (handoff.cc): no candidates, no traces; they do not link the harness, whose
# counting operator new would be a lock between the threads.
microbench_exes += executable('handoff', 'handoff.cc', cpp_args : werror_args, dependencies : [thread_dep])

# The receiver window as a whole (window.cc): it takes the library's window and the reference of the library's test of it, so
# it is built where the library's source tree is known.
if mdp_source != ''
    microbench_exes += executable('window', 'window.cc',
        cpp_args : werror_args + ['-I' + mdp_source / 'src' / 'mdp', '-I' + mdp_source / 'tests'],
        dependencies : [microbench_dep, mdp_dep])
endif
