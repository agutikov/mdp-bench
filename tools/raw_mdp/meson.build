# raw_mdp: one pair over the library's wire format and windows and nothing else of the library (docs/raw-programs.md). It
# compiles against the library's own headers, so it needs the source tree, and reads the time stamp counter, so it is built
# on x86 only.
if mdp_source != '' and host_machine.cpu_family() in ['x86', 'x86_64']
    raw_mdp_exe = executable('raw_mdp', 'raw_mdp.cc',
        include_directories : include_directories('../bench'),
        cpp_args : src_args + ['-I' + mdp_source / 'src' / 'mdp'],
        dependencies : external_deps + [mdp_dep])
endif
