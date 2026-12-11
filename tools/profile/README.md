# tools/profile

A profile is one job: the command is the whole of it; raw data stay in `runs/profiles/`, `--publish DIR` copies the small derived files.

| Entry | What it is |
| --- | --- |
| `profile.py` | runs a profile job |
| `configs.toml` | the jobs: a point of a sweep each |
| `configs_1k.toml` | the jobs of the one-way 1 KiB points |
| `probe_1k.toml` | quick-runner points that tell a window-bound rate from a thread-bound one |
| `flamegraph.py` | folded stacks to a deterministic SVG |
| `frame_shares.py` | share of a thread's samples in chosen frames |
| `cost_split.py` | where each thread's time per message goes |
| `send_side.py` | what bounds a one-way point when no thread is saturated |
| `syscall_tap.c` | the preloaded tap of socket calls and waits `send_side.py` uses |
| `raw_reference.py` | what the kernel's datagram path gives for datagrams of the library's size |
| `probe_pairs.py` | one-way 1 KiB with many connections at once |
| `large_transfer.py` | long messages by the memory the receiver gets for them (huge pages or not) |
