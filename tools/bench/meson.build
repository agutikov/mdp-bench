# The baselines of the benchmarks: raw UDP with sendmmsg/recvmmsg, length-prefixed TCP and messages over SCTP. They speak the test payload of
# src/peer and write the summary, the statistics, the series and the verdicts of mdp_peer, and link none of the library
# (tools/check_baselines.sh). Built with the tree; their self-tests are tests/bench.
bench_common = static_library('bench_common', 'bench_common.cc',
    cpp_args : werror_args,
    dependencies : [peer_common_dep, mdp_headers_dep, thread_dep])
bench_dep = declare_dependency(link_with : bench_common, include_directories : include_directories('.'),
    dependencies : [peer_common_dep, mdp_headers_dep, thread_dep])

udp_mmsg_exe = executable('udp_mmsg', 'udp_mmsg.cc',
    cpp_args : werror_args,
    dependencies : [bench_dep])
tcp_framed_exe = executable('tcp_framed', 'tcp_framed.cc',
    cpp_args : werror_args,
    dependencies : [bench_dep])
sctp_msg_exe = executable('sctp_msg', 'sctp_msg.cc',
    cpp_args : werror_args,
    dependencies : [bench_dep])

# The raw programs of the ladder of raw limits (docs/raw-programs.md): memory, UDP with sendmmsg/recvmmsg, TCP with writev, SCTP with sendmmsg/recvmmsg (the kernel's, the header netinet/sctp.h of lksctp-tools; no library). A busy
# loop over a pool and counters; they link nothing of the library and nothing of bench_common.
raw_mem_exe = executable('raw_mem', 'raw_mem.cc', cpp_args : werror_args, dependencies : [thread_dep])
raw_mmsg_exe = executable('raw_mmsg', 'raw_mmsg.cc', cpp_args : werror_args, dependencies : [thread_dep])
raw_tcp_exe = executable('raw_tcp', 'raw_tcp.cc', cpp_args : werror_args, dependencies : [thread_dep])
raw_sctp_exe = executable('raw_sctp', 'raw_sctp.cc', cpp_args : werror_args, dependencies : [thread_dep])
