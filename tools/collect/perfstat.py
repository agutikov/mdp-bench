"""Hardware counters (cycles, instructions, cache misses) of a process through `perf stat -p`.

Used only where the host permits it (`kernel.perf_event_paranoid`). The collectors never change the sysctl and never
run anything privileged: when the counters are not permitted the figures are unavailable, with the reason and the
command the owner may run. At paranoid level 2 the counters of one's own processes are permitted for user space
only (`cycles:u`); level 1 adds the kernel's share, which on loopback is most of the work of a datagram.

`perf stat -p` looks for the exit of its target about once a second, and every run would wait that out. So once the
target is gone (reaped, or a zombie) it is told with SIGINT, on which it prints the counts at once; the counters of a
process that has ended no longer move, so the counts are the same.
"""
import os
import re
import signal
import subprocess
import time

import common

# A perf that has only just started has not installed its handler of SIGINT yet: it is not signalled before this age.
ATTACH_S = 0.3
POLL_S = 0.01

PARANOID = "/proc/sys/kernel/perf_event_paranoid"
EVENTS = ("cycles", "instructions", "cache-misses")
NAMES = {"cycles": "cycles", "instructions": "instructions", "cache-misses": "cache_misses"}
OWNER_USER = "sudo sysctl -w kernel.perf_event_paranoid=2   # user-space counters of one's own processes"
OWNER_KERNEL = "sudo sysctl -w kernel.perf_event_paranoid=1   # adds kernel-space counters (cycles in system calls)"


def paranoid():
    return common.read_int(PARANOID)


def scope_for(level):
    """"user" counts `:u` events (paranoid 2 allows them), "user+kernel" plain events (paranoid 1 or lower); None: no counters."""
    if level is None:
        return "user"  # unreadable: try, perf says whether it is permitted
    if level >= 3:
        return None
    return "user" if level == 2 else "user+kernel"


def gone(pid):
    """Whether the process has ended: no entry in /proc, or a zombie."""
    try:
        with open("/proc/%d/stat" % pid) as f:
            return f.read().rsplit(")", 1)[1].split()[0] in ("Z", "X")
    except (FileNotFoundError, ProcessLookupError):
        return True
    except (OSError, IndexError):
        return False  # unknown: perf is left to find out itself


def parse_csv(text):
    """Event counts from `perf stat -x,` output. Hybrid CPUs list an event once per core type (`cpu_core/cycles/u`):
    the counts add up, an event is available when some core type counted it.

    Returns {event: {"value": int, "running_percent": min, "why": str|None}} for the events seen.
    """
    out = {}
    for line in text.splitlines():
        f = line.split(",")
        if len(f) < 3:
            continue
        m = re.fullmatch(r"(?:\w+/)?(cycles|instructions|cache-misses)(?:/u|/k|:u|:k)?(?:/)?", f[2].strip())
        if not m:
            continue
        ev = m.group(1)
        e = out.setdefault(ev, {"value": None, "running_percent": None, "why": None})
        raw = f[0].strip()
        if re.fullmatch(r"\d+", raw):
            e["value"] = (e["value"] or 0) + int(raw)
            if len(f) > 4 and re.fullmatch(r"[\d.]+", f[4].strip() or "x"):
                pct = float(f[4])
                e["running_percent"] = pct if e["running_percent"] is None else min(e["running_percent"], pct)
        elif e["why"] is None:
            e["why"] = raw.strip("<>") or "no count"
    return out


class PerfStat:
    """`perf stat` attached to a pid; finish() waits for the process to exit and returns the `perf` section."""

    def __init__(self, pid):
        self.pid = pid
        self.proc = None
        self.reason = None
        self.level, _ = paranoid()
        tool = common.which("perf")
        scope = scope_for(self.level)
        if tool is None:
            self.reason = "perf not found in PATH"
        elif scope is None:
            self.reason = "kernel.perf_event_paranoid is %d: no unprivileged counters" % self.level
        else:
            self.scope = scope
            suffix = ":u" if scope == "user" else ""
            ev = ",".join(e + suffix for e in EVENTS)
            try:
                self.started = time.monotonic()
                self.proc = subprocess.Popen([tool, "stat", "-x,", "-e", ev, "-p", str(pid)], stdout=subprocess.PIPE,
                                             stderr=subprocess.STDOUT, text=True)
            except OSError as e:
                self.reason = "perf could not start: %s" % e

    def _end(self, timeout):
        """Wait until perf has ended by itself; tell it to print once its target has ended, or when `timeout` is over."""
        deadline = time.monotonic() + timeout
        while self.proc.poll() is None:
            now = time.monotonic()
            if now >= deadline or (now - self.started >= ATTACH_S and gone(self.pid)):
                self.proc.send_signal(signal.SIGINT)  # perf prints the counts so far on SIGINT
                return
            time.sleep(POLL_S)

    def finish(self, timeout=10):
        if self.proc is None:
            return self._unavailable(self.reason)
        self._end(timeout)
        try:
            out, _ = self.proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            out, _ = self.proc.communicate()
        counts = parse_csv(out)
        if not any(e["value"] is not None for e in counts.values()):
            lines = [l for l in out.splitlines() if l.strip() and not l.startswith("#")]
            why = lines[0].strip() if lines else "perf printed nothing"
            if re.search(r"[Pp]ermission|paranoid|not allowed|EACCES|EPERM", out):
                why = "perf is not permitted: " + why
            return self._unavailable(why)
        sec = common.ok(scope=self.scope, basis="process life from attach")
        if self.scope == "user":
            sec["note"] = "user-space only: the kernel's share of the work is not counted"
            sec["owner_command"] = OWNER_KERNEL + "  (not run by the collectors)"
        for ev in EVENTS:
            e = counts.get(ev)
            if e is None or e["value"] is None:
                sec[NAMES[ev]] = common.unavailable((e or {}).get("why") or "perf did not report it")
            else:
                sec[NAMES[ev]] = common.ok(value=e["value"], running_percent=e["running_percent"])
        return sec

    def _unavailable(self, reason):
        extra = {}
        if self.level is not None:
            extra["perf_event_paranoid"] = self.level
        if self.level is not None and self.level >= 3:
            extra["owner_command"] = OWNER_USER + "  (not run by the collectors)"
        return common.unavailable(reason, **extra)
