#!/usr/bin/env python3
"""cost_split.py PROFILE_FOLDER [--tap FILE.json --point ID] [--without ROW[@ROLE THREAD]]... [--rest N]: where each thread's time
per message goes.

PROFILE_FOLDER is a folder of `profile.py run` (or what it published). Per thread of both processes, in nanoseconds per message of
the counter window's rate:

  on CPU      the thread's user and system time (/proc; interrupt time, the loopback's softirq included, is not in it)
  user        the user time, shared out by the user-space samples: every sample goes to the first rule of RULES that a frame of
              its stack matches, so what a function does through a mechanism (a lock, an allocation, a clock read, a counter) counts
              as the mechanism and only the rest of it as the function's own subject
  kernel      the system time. With --tap (a file of `send_side.py report --json`, the point named by --point) it is split into
              the CPU time inside sendmmsg and recvmmsg and the rest (futex waits and wake-ups, context switches, sleeps, page faults),
              and the time the thread waited off the CPU for a held mutex is added as a row of its own

--without answers "what rate could this thread-by-thread arithmetic reach if a cost were gone" (it needs --tap): each named row of the
table, of every thread or of the one after @, is set to zero; the largest remaining "on CPU or waiting for a mutex" gives the most
messages a second that the occupancy of one thread allows. It supposes that a removed cost leaves nothing in its place and that nothing
else (an open window too small for the loop's latency) holds the rate.

The tap is another run than the profile; its figures are taken per message of its own rate. --rest N prints the N heaviest stacks
that only the last rules took, which is how the rules are checked.
"""
import argparse
import collections
import json
import os
import re
import statistics
import sys

# (category, pattern over the folded stack); the first that matches takes the sample
RULES = [
    ("idle: looking for work", r"engine_idle|spin_yield|sched_yield|wait_for_work"),
    ("clock reads", r"clock_gettime|steady_clock::now|system_clock::now"),
    ("allocation and free", r"operator_new|operator_delete|(^|;)(cfree|free|malloc|realloc|calloc)(;|$)|default_delete|__new_allocator<>::(de)?allocate|"
                            r"_M_allocate_node|_M_deallocate_node|tcmalloc|tc_new|tc_delete|_M_release;\[(libc|libtcmalloc)"),
    ("wake-ups and waits", r"pthread_cond_|condition_variable|__condvar|__gthread_cond|notify_one|notify_all|send_wake|engine_wake|sleepers|ppoll|eventfd|futex|nanosleep|sleep_for"),
    ("lock and unlock", r"pthread_mutex|__gthread_mutex|std::mutex::|__lll_lock"),
    ("statistics", r"count_rx|count_tx|count_taken|count_decided|count_sent|(^|;)mdp::add(;|$)|latency_set|histogram|time_outcome|recovery|trace_ring|note_anomalies"),
    ("copies", r"__copy_or_move|__copy_move|memcpy|memmove|__copy_fn|char_traits<>::copy"),
    ("shared_ptr counts", r"_Sp_counted_base|__shared_count|__shared_ptr|shared_ptr<>|__exchange_and_add"),
    ("queues between threads", r"spsc_queue|message_states_table|engine_lock|take_send_queue"),
    ("confirmations", r"handle_confirm_msg|on_entries|publish_events|push_event|sender_prepare_service_messages|sstate_prepare_confirmations|"
                      r"encode_confirmation|for_each_entry|receiver_window::poll|on_watermark|::observe"),
    ("containers and lookups", r"receiver_window|sender_window|pending_ring|pending_map|peer_table|peer_for|get_peer|std::deque|_Deque|_Rb_tree|std::map<>|id_table"),
    ("datagrams: parse, build, hand over", r"mdp::wire|sstate_|sender_build_batch|sstate_group|handle_datagram|handle_data_msg|handle_rcvd_msgs|collect_tx|"
                                           r"send_segmented|receive_step|send_round|engine_turn|engine_loop|receiver_thread|sender_thread|filter_rx"),
    ("library calls: other", r"mdp::"),
    ("the application", r"."),
]
ORDER = [name for name, _ in RULES]


def category(stack):
    for name, pattern in RULES:
        if re.search(pattern, stack):
            return name
    return "the application"


def folded(path):
    with open(path, encoding="utf8", errors="surrogateescape") as f:
        for line in f:
            if line.strip():
                stack, n = line.rsplit(" ", 1)
                yield stack, int(n)


def tap_of(path, point):
    """The medians over the runs of one point of a `send_side.py report --json` document."""
    with open(path, encoding="utf8") as f:
        runs = json.load(f)[point]
    keys = {k for r in runs for k in r}
    return {k: statistics.median([r[k] for r in runs if k in r]) for k in keys}


def split(folder, tap=None):
    """(rate, [(role, thread)], {(role, thread): {row: ns per message}}, {(role, thread): [(stack, samples) of the last rules]})."""
    with open(os.path.join(folder, "profile.json"), encoding="utf8") as f:
        log = json.load(f)
    rate = log["window_rates"]["stat"]
    derived = os.path.join(folder, "derived")
    if not os.path.isdir(derived):
        derived = folder
    threads, table, rest = [], {}, {}
    for row in log["threads_counters_window"]:
        role, thread = row["process"], row["thread"]
        path = os.path.join(derived, "%s-%s.folded" % (role, thread))
        if row["busy"] < 0.01 or thread == "mdp_peer" or not os.path.exists(path):
            continue
        key = (role, thread)
        threads.append(key)
        stacks = list(folded(path))
        total = sum(n for _, n in stacks)
        cell = collections.Counter()
        for stack, n in stacks:
            cell[category(stack)] += n
        rest[key] = sorted(((s, n / total) for s, n in stacks if category(s) in ORDER[-3:]), key=lambda x: -x[1])
        per = 1e9 / rate
        t = {name: row["user"] * per * cell[name] / total for name in ORDER}
        t["user, together"] = row["user"] * per
        t["kernel, together"] = row["system"] * per
        t["on CPU, together"] = row["busy"] * per
        if tap:
            prefix = "%s.%s." % (role, thread)
            calls = 0.0
            for call in ("sendmmsg", "recvmmsg"):
                if prefix + call + "_calls_s" in tap:
                    share = (tap[prefix + call + "_cpu_ns_per_dgram"] * tap[prefix + call + "_dgrams_per_call"] * tap[prefix + call + "_calls_s"]) / 1e9
                    calls += share * 1e9 / tap["rate"]
            t["kernel: sendmmsg and recvmmsg"] = calls
            # the tap's own run has a rate of its own; the rest of the kernel time is what the profile's run has beyond it
            t["kernel: the rest"] = max(0.0, t["kernel, together"] - calls)
            t["off CPU: waiting for a mutex"] = tap.get(prefix + "mutex_wait_share", 0.0) * 1e9 / tap["rate"]
            t["on CPU or waiting for a mutex"] = t["on CPU, together"] + t["off CPU: waiting for a mutex"]
        table[key] = t
    return rate, threads, table, rest


def render(rate, threads, table, tap):
    rows = ORDER + ["user, together"]
    if tap:
        rows += ["kernel: sendmmsg and recvmmsg", "kernel: the rest", "kernel, together", "on CPU, together", "off CPU: waiting for a mutex",
                 "on CPU or waiting for a mutex"]
    else:
        rows += ["kernel, together", "on CPU, together"]
    order = [("req", "peer-gen"), ("req", "mdp-engine"), ("req", "mdp-send"), ("resp", "mdp-recv"), ("resp", "mdp-engine"), ("resp", "peer-rx"),
             ("resp", "mdp-send"), ("req", "mdp-recv"), ("req", "peer-evt")]
    cols = [k for k in order if k in table] + [k for k in threads if k not in order]
    out = ["messages a second over the counter window: %.0f (%.0f ns a message); ns a message:" % (rate, 1e9 / rate), "",
           "| | " + " | ".join("%s %s" % k for k in cols) + " | all |", "| --- |" + " --- |" * (len(cols) + 1)]
    for row in rows:
        values = [table[k].get(row, 0.0) for k in cols]
        if row in ORDER and sum(values) < 5:
            continue
        out.append("| %s | " % row + " | ".join("%.0f" % v for v in values) + " | %.0f |" % sum(values))
    return "\n".join(out) + "\n"


def without(threads, table, removals):
    """[(thread, remaining ns per message)], the largest first, with the rows of removals ("ROW" or "ROW@ROLE THREAD") set to zero."""
    rows = {name for t in table.values() for name in t}
    left = {k: table[k]["on CPU or waiting for a mutex"] for k in threads}
    for removal in removals:
        row, _, only = removal.partition("@")
        if row not in rows:
            raise SystemExit("--without %s: not a row of the table" % removal)
        hit = [k for k in threads if not only or "%s %s" % k == only]
        if not hit:
            raise SystemExit("--without %s: not a thread of the table" % removal)
        for k in hit:
            left[k] -= table[k].get(row, 0.0)
    return sorted(left.items(), key=lambda x: -x[1])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--tap", help="a document of `send_side.py report --json`")
    ap.add_argument("--point", help="the point of the tap document")
    ap.add_argument("--without", action="append", default=[])
    ap.add_argument("--rest", type=int, default=0)
    a = ap.parse_args()
    if bool(a.tap) != bool(a.point):
        ap.error("--tap and --point go together")
    if a.without and not a.tap:
        ap.error("--without needs --tap")
    tap = tap_of(a.tap, a.point) if a.tap else None
    rate, threads, table, rest = split(a.folder, tap)
    if a.without:
        left = without(threads, table, a.without)
        print("ns a message left: " + ", ".join("%s %s %.0f" % (k + (v,)) for k, v in left))
        print("at most %.2f M messages a second (the thread %s %s)" % ((1e3 / left[0][1],) + left[0][0]))
        return
    sys.stdout.write(render(rate, threads, table, tap))
    for key in threads if a.rest else []:
        print("\n%s %s" % key)
        for stack, share in rest[key][: a.rest]:
            print("  %5.1f %%  %s" % (100 * share, ";".join(stack.split(";")[-4:])))


if __name__ == "__main__":
    main()
