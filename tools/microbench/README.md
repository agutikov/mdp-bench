# tools/microbench

One executable an area; every candidate is fed recorded inputs and must give the reference's answer before a number is printed.

| Entry | What it is |
| --- | --- |
| `harness.cc` `harness.h` | the common part and the counting allocator |
| `record.py` | records inputs from runs of the peer |
| `trace_tap.c` | the preloaded tap `record.py` uses |
| `inputs/` | the recorded traces (data) |
| `alloc.cc` | the storage of a payload |
| `confirm.cc` | which ids and blocks were received |
| `copy.cc` | the bytes of a datagram on the way to the kernel |
| `handoff.cc` | handing work from one thread to another |
| `lookup.cc` | message id to record at the sender |
| `peers.cc` | address to peer |
| `queue.cc` | the queue of retransmission deadlines |
| `sync.cc` | counters and clock reads of a datagram |
| `window.cc` | the receiver window as a whole |
| `idle.py` | what an idle context costs |
| `meson.build` | builds them |
