# mdp_calls: what the calls of the library cost, through its public headers only (docs/raw-programs.md).
mdp_calls_exe = executable('mdp_calls', 'mdp_calls.cc',
    include_directories : include_directories('../bench'),
    cpp_args : src_args,
    dependencies : external_deps + [mdp_dep])
