# tools/probe_buffer_layout

Probes of the kernel, not part of the library or the tests. `probe_odirect` writes to the drive under the directory it is given.

| Entry | What it is |
| --- | --- |
| `probe_odirect.cc` | which buffer layouts `pwritev(O_DIRECT)` accepts |
| `probe_udp_offload.cc` | segmentation offload, receive coalescing and `MSG_ZEROCOPY` with separate header and payload buffers |
| `run.sh` | builds and runs both |
