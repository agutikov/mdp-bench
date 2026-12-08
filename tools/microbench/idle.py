#!/usr/bin/env python3
"""The cost of a context with no traffic: what its library threads cost over a fixed window, and how often they wake.

    idle.py BUILD [BUILD ...] [--seconds S] [--cpu N]

BUILD is a build folder of tools/builds.py make. For each build two mdp_peer processes are started: a receiver, and a sender
that sends one message to it and then lingers, so each context has a peer to heartbeat to, and then nothing is sent. After
a second for the message to settle the threads of both processes are read twice, S seconds apart (default 10), from /proc:
CPU time (user plus system) and voluntary context switches of the library's threads (`mdp-engine`, or `mdp-send` and
`mdp-recv`) and, together, of the other threads (`application`: the peer's own, which wait in calls of the library).
Prints one line per build and thread: the CPU of the thread as a share of one CPU, and its wake-ups a second (voluntary switches: a thread that waits
and is woken, by a timer or by a notification, switches once). Orientation only: a probe of the host it runs on; the
processes are pinned to --cpu (default 2) so that no other CPU is touched.
"""
import argparse
import os
import re
import signal
import subprocess
import sys
import tempfile
import time


def threads(pid):
    out = {}
    for tid in os.listdir('/proc/%d/task' % pid):
        base = '/proc/%d/task/%s' % (pid, tid)
        try:
            name = open(base + '/comm').read().strip()
            stat = open(base + '/stat').read().rsplit(')', 1)[1].split()
            ticks = int(stat[11]) + int(stat[12])
            vol = 0
            for line in open(base + '/status'):
                if line.startswith('voluntary_ctxt_switches'):
                    vol = int(line.split()[1])
        except FileNotFoundError:
            continue
        out[name] = (ticks / os.sysconf('SC_CLK_TCK'), vol)
    return out


def probe(build, seconds, cpu):
    peer = os.path.join(build, 'src', 'peer', 'mdp_peer')
    recv = subprocess.Popen(['taskset', '-c', str(cpu), peer, '--listen', ':0', '--duration', str(seconds + 20) + 's',
                             '--port-base', '39000'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    port = None
    for _ in range(200):
        line = recv.stdout.readline()
        match = re.search(r'listening on [0-9.]+:(\d+)', line)
        if match:
            port = match.group(1)
            break
    if port is None:
        recv.kill()
        raise SystemExit('could not read the receiver\'s port from its output')
    send = subprocess.Popen(['taskset', '-c', str(cpu), peer, '--dest', '127.0.0.1:' + port, '--count', '1', '--size', '4KiB',
                             '--linger', str(seconds + 10) + 's', '--quiet', '--port-base', '39200'],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    result = {}
    try:
        a = {p.pid: threads(p.pid) for p in (recv, send)}
        t0 = time.monotonic()
        time.sleep(seconds)
        b = {p.pid: threads(p.pid) for p in (recv, send)}
        dt = time.monotonic() - t0
        for who, p in (('receiver', recv), ('sender', send)):
            others = [0.0, 0.0]
            for name, (c1, v1) in b[p.pid].items():
                c0, v0 = a[p.pid].get(name, (0, 0))
                if name.startswith('mdp-'):
                    result[(who, name)] = ((c1 - c0) / dt, (v1 - v0) / dt)
                else:
                    others[0] += (c1 - c0) / dt
                    others[1] += (v1 - v0) / dt
            result[(who, 'application')] = tuple(others)
    finally:
        for p in (recv, send):
            p.send_signal(signal.SIGTERM)
        for p in (recv, send):
            try:
                p.wait(10)
            except subprocess.TimeoutExpired:
                p.kill()
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('builds', nargs='+')
    ap.add_argument('--seconds', type=int, default=10)
    ap.add_argument('--cpu', type=int, default=2)
    args = ap.parse_args()
    print('%-40s %-9s %-11s %10s %12s' % ('build', 'process', 'thread', 'CPU share', 'wake-ups/s'))
    for build in args.builds:
        for (who, name), (share, wakes) in sorted(probe(build, args.seconds, args.cpu).items()):
            print('%-40s %-9s %-11s %10.5f %12.0f' % (os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(build)))) or build,
                                                    who, name, share, wakes))


if __name__ == '__main__':
    sys.exit(main())
