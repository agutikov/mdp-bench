# Results

Records of measurements. A page carries the command that takes its numbers again; the raw data of a take stay in `runs/`, which git ignores. Every number here is orientation only: one laptop, the loopback.

| Folder | What is in it |
| --- | --- |
| [0.0.1/](0.0.1/README.md) | MDP version 0.0.1 and its comparison with other transports: the reference for later builds |
| [tcp/](tcp/README.md) | the kernel's TCP and the baseline `tcp_framed` |
| [udp/](udp/README.md) | the kernel's UDP path and the baseline `udp_mmsg` |
| [sctp/](sctp/README.md) | the kernel's SCTP and the baseline `sctp_msg` |
| [iperf/](iperf/README.md) | iperf2 and iperf3 against the raw programs |
| [raw/](raw/README.md) | the raw transports side by side at 64 B and 4 KiB |
| [raw_mdp/](raw_mdp/README.md) | the protocol alone, without the library |
| [memory/](memory/README.md) | what the host's memory gives a copy, and the ceiling a model puts on message rates |
