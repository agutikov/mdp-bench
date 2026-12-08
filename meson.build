project('mdp-bench', ['c', 'cpp'],
    version: '0.1',
    license: 'LGPL-3.0-or-later',
    meson_version: '>=0.63',
    default_options: ['cpp_std=c++23', 'buildtype=release'])

fs = import('fs')
python = find_program('python3')
thread_dep = dependency('threads')
cxx = meson.get_compiler('cpp')

spdlog_dep = dependency('spdlog', required : false)
if not spdlog_dep.found()
    error('spdlog required, please install e.g. "apt install libspdlog-dev"')
endif
# Glaze (JSON) and CLI11 (the command lines) are header-only.
assert(cxx.has_header('glaze/glaze.hpp'), 'Glaze required, please install e.g. the "glaze" package')
assert(cxx.has_header('CLI/CLI.hpp'), 'CLI11 required, please install e.g. "apt install libcli11-dev"')

external_deps = [thread_dep, spdlog_dep]

# ------------------------------------------------------------------------------------------------------ the allocator
# The meson option allocator: which malloc the programs that run the library use, a choice of the application. It takes the
# place of the C library's only when it is searched before it, and a program refers to none of its names, so it is linked
# whether or not the linker sees a use (tests/test_allocator.py).
allocator_link_args = []
allocator = get_option('allocator')
if allocator != 'system'
    if get_option('b_sanitize') != 'none'
        error('-Dallocator=' + allocator + ': a sanitizer replaces malloc itself; build with -Dallocator=system')
    endif
    allocator_names = {
        'jemalloc' : ['jemalloc', 'jemalloc'],
        'tcmalloc' : ['libtcmalloc_minimal', 'tcmalloc_minimal'],
        'mimalloc' : ['mimalloc', 'mimalloc'],
    }
    allocator_dep = dependency(allocator_names[allocator][0], required : true)
    allocator_link_args = ['-L' + allocator_dep.get_variable(pkgconfig : 'libdir'),
        '-Wl,--push-state,--no-as-needed', '-l' + allocator_names[allocator][1], '-Wl,--pop-state']
endif

# ------------------------------------------------------------------------------------------------------ the library
# mdp is built on its own and named here: -Dmdp_build=<its build folder>, or an installed mdp.
#   mdp_headers_dep  the public headers only (the baselines may see nothing else, and link none of the library)
#   mdp_dep          the headers and the library, and the allocator
mdp_build = get_option('mdp_build')
mdp_source = get_option('mdp_source')
if mdp_source != '' and not fs.is_absolute(mdp_source)
    mdp_source = meson.current_source_dir() / mdp_source
endif
if mdp_build != ''
    if not fs.is_absolute(mdp_build)
        mdp_build = meson.current_source_dir() / mdp_build
    endif
    described = run_command(python, files('tools/mdp_tree.py'), 'describe', mdp_build, check : true).stdout().strip().split('\n')
    if mdp_source == ''
        mdp_source = described[0]
    endif
    mdp_build = described[3]
    if get_option('mutations') and described[1] != 'true'
        error('-Dmutations=true needs an mdp build configured with -Dmutations=true: ' + mdp_build)
    endif
    if described[2] != get_option('b_sanitize')
        error('b_sanitize is "' + get_option('b_sanitize') + '", the mdp build has "' + described[2] + '": build both alike')
    endif
    # build/include/mdp/ of the mdp build holds copies of the public headers and nothing else
    mdp_headers_dep = declare_dependency(compile_args : ['-I' + mdp_build / 'include'], dependencies : [spdlog_dep])
    mdp_dep = declare_dependency(dependencies : [mdp_headers_dep, cxx.find_library('mdp', dirs : [mdp_build / 'src' / 'mdp'])],
        link_args : allocator_link_args)
else
    if get_option('mutations')
        error('-Dmutations=true needs -Dmdp_build=<an mdp build configured with -Dmutations=true>')
    endif
    installed_mdp = dependency('mdp')
    mdp_dep = declare_dependency(dependencies : [installed_mdp], link_args : allocator_link_args)
    mdp_headers_dep = installed_mdp.partial_dependency(compile_args : true, includes : true)
endif

# what the tools and tests read to find the library again (tools/mdp_tree.py)
configure_file(input : 'tools/mdp.json.in', output : 'mdp.json',
    configuration : {'MDP_SOURCE' : mdp_source, 'MDP_BUILD' : mdp_build})

# ------------------------------------------------------------------------------------------------------ warnings
werror_args = ['-Werror']
src_warnings_clean = ['-Wall', '-Wextra', '-Wpedantic', '-Wnon-virtual-dtor', '-Woverloaded-virtual',
    '-Wdouble-promotion', '-Wformat=2', '-Wshadow', '-Wconversion', '-Wsign-conversion', '-Wold-style-cast']
src_warnings_open = []
if cxx.get_id() == 'clang'
    src_warnings_clean += ['-Wnull-dereference']
else
    src_warnings_open += ['-Wnull-dereference']
endif
src_args = werror_args
if get_option('src_warnings') == 'gate'
    src_args = werror_args + cxx.get_supported_arguments(src_warnings_clean)
elif get_option('src_warnings') == 'review'
    src_args = cxx.get_supported_arguments(src_warnings_clean + src_warnings_open)
endif

mutation_args = []
if get_option('mutations')
    mutation_args = ['-DMDP_MUTATIONS']
endif

subdir('src/peer')
subdir('tools/bench')
subdir('tools/raw_mdp')
subdir('tools/mdp_calls')
subdir('tools/microbench')

if mdp_source != ''
    subdir('tests')
else
    warning('no mdp source tree (-Dmdp_source or -Dmdp_build): the tests are not built')
endif
