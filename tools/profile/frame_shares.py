#!/usr/bin/env python3
"""frame_shares.py PROFILE_FOLDER: the inclusive share of the samples of each library thread (`mdp-engine`, or `mdp-recv` and `mdp-send`;
requester and responder) in the frames of a few patterns, and each pattern's share of the CPU per request or message: the share of the samples
times the thread's user time over the busy time (user + system) of all threads of both processes, the library threads added.
Reads `summary.txt` and `derived/*.folded` of a folder of `profile.py run`. The patterns are those of the tables of the candidate
briefs (window frames, node containers, allocation, locks, copies, `shared_ptr` counts, counters, `peer_for`, clock reads).
The last line is of every thread of both processes, the application's included (the payload is copied in `send()` of the caller's
thread and released by the one that took the message): the share of the CPU of the samples that are in an allocation or a release and
below `mdp::buffer`'s constructor or destructor (`payload buffer`), below that or a shared pointer's control block (`buffer or control
block`), and of every allocation (`all allocation`)."""
import re, sys, os
d = sys.argv[1]   # profile folder
summ = open(os.path.join(d, 'summary.txt')).read()
rows = {}
for l in summ.splitlines():
    m = re.match(r'(req|resp)\s+(\S+)\s+\d+\s+([\d.]+)\s+[\d.]+\s+([\d.]+)\s+([\d.]+)\s+', l)
    if m and m.group(2) != 'mdp_peer':
        rows[(m.group(1), m.group(2))] = (float(m.group(4)), float(m.group(5)))
total = sum(u + s for u, s in rows.values())
pats = {'receiver_window': r'receiver_window::', 'rw::poll': r'receiver_window::poll', 'sender_window': r'sender_window::',
        'lock': r'pthread_mutex_lock|pthread_mutex_unlock|__gthread_mutex|std::mutex::|lock_guard',
        'alloc': r'operator_new|deallocate|cfree|operator_delete', 'copy': r'__copy_move|memcpy|memmove|mdp::buffer::buffer|sstate_prepare_data_msg',
        'shared_ptr': r'_Sp_counted|__shared_count|shared_ptr', 'counters': r'fetch_add|stat_counters|count_tx|count_rx',
        'peer_for': r'peer_for', 'clock': r'clock_gettime|steady_clock::now',
        'rb_tree': r'_Rb_tree', 'map/set': r'std::map|std::set|_Rb_tree'}
acc = {k: 0.0 for k in pats}
print(d, 'total busy (all threads, both processes) %.3f' % total)
for role in ('req', 'resp'):
    for th in ('mdp-engine', 'mdp-recv', 'mdp-send'):
        f = os.path.join(d, 'derived', '%s-%s.folded' % (role, th))
        if (role, th) not in rows or not os.path.exists(f):
            continue
        r = [(l.rsplit(' ', 1)[0], int(l.rsplit(' ', 1)[1])) for l in open(f) if l.strip()]
        tot = sum(c for _, c in r)
        u = rows[(role, th)][0]
        out = []
        for k, p in pats.items():
            sh = sum(c for s, c in r if re.search(p, s)) / tot
            acc[k] += sh * u / total
            out.append('%s %.1f' % (k, 100 * sh))
        print('%-5s %-9s samples %5d user %.3f: %s' % (role, th, tot, u, ' | '.join(out)))
print('share of CPU per request (the library threads, user, %): ' + ', '.join('%s %.1f' % (k, 100 * v) for k, v in acc.items()))

# every thread, the application's too: allocation and release of the payload buffers
alloc_leaf = re.compile(r'(^|;)(operator_new|operator_delete|cfree|free|malloc|_int_free|_int_malloc)(;|$)')
buffer_frames = re.compile(r'mdp::buffer::buffer|mdp::buffer::~buffer')
block_frames = re.compile(r'mdp::buffer::buffer|mdp::buffer::~buffer|make_shared|_Sp_counted_ptr_inplace|_M_dispose|~shared_ptr|~__shared_count|_M_release')
every = {'all allocation': 0.0, 'buffer or control block': 0.0, 'payload buffer': 0.0}
for (role, th), (u, _) in sorted(rows.items()):
    f = os.path.join(d, 'derived', '%s-%s.folded' % (role, th))
    if not os.path.exists(f):
        continue
    r = [(l.rsplit(' ', 1)[0], int(l.rsplit(' ', 1)[1])) for l in open(f) if l.strip()]
    tot = sum(c for _, c in r)
    if not tot:
        continue
    in_alloc = [(s, c) for s, c in r if alloc_leaf.search(s)]
    for k, rx in (('all allocation', None), ('buffer or control block', block_frames), ('payload buffer', buffer_frames)):
        every[k] += sum(c for s, c in in_alloc if rx is None or rx.search(s)) / tot * u / total
print('share of CPU per request (every thread of both processes, user, %): ' + ', '.join('%s %.2f' % (k, 100 * v) for k, v in every.items()))
