#!/usr/bin/env python3
"""ladder_page.py: the ladder of raw limits, results/0.0.1/ladder.md: what a message costs at every level from a copy in memory to the
library as an application uses it, what each level adds over the one below, every call of the library with its cost, and the tables of
the detail.

    tools/results/ladder_page.py            rewrites the page from the committed takes
    tools/results/ladder_page.py --check    fails when the page is not what the committed takes give, or the take lacks what the page claims
    tools/results/ladder_page.py --print    prints the page

The takes are in results/: ladder/ladder.json (the rungs), ladder/levels.json (the levels at 1 KiB and the library at 4 KiB),
ladder/memory.json (the memory, by threads), ladder/pairs.json (many connections), ladder/examples.json (the examples of the library),
ladder/competitors.json (the library against framed TCP, raw UDP and SCTP) and profiles/ (where the library's time goes), every run with
its command and the host state; `tools/bench/ladder.py take` takes them. This tool adds the sums, the fractions and the model of
tools/results/memory_bound.py; it reads no clock and runs nothing but git. Every number is orientation only.
"""
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import memory_bound as mb  # noqa: E402
import competitors_page  # noqa: E402
import memory_page  # noqa: E402
import mdp_tree  # noqa: E402

BENCH = HERE.parents[1]
TAKE = BENCH / "results/ladder/ladder.json"
LEVELS = BENCH / "results/ladder/levels.json"
PAIRS = BENCH / "results/ladder/pairs.json"
MEMORY = BENCH / "results/ladder/memory.json"
EXAMPLES = BENCH / "results/ladder/examples.json"
PROFILE = BENCH / "results/profiles/oneway_1k_consume_window4096_defaults"
TAP_POINT = "consume-4096"
HEADERS = "include/mdp"  # of mdp, at the commit the levels were taken at
CLASSES = (("context.h", "context", ""), ("batch.h", "batch_sender", "batch_sender::"), ("batch.h", "batch_receiver", "batch_receiver::"),
           ("batch.h", "message_claim", "message_claim::"))
FREE = (("batch.h", "linearize"),)  # the free functions of the interface (those of config.h are setup)
PAGE = BENCH / "results/0.0.1/ladder.md"
SIZES = (64, 1024, 4096)
RESENT_SAID = 0.005  # a row of the library says the share of bytes sent again from this share on
LINE = 6e6  # the reference line: messages of 1 KiB a second between one pair (memory-ceiling.md)
RAW = (("1a", "rung1a", "recv_datagrams_per_s", "raw_mmsg"), ("1b", "rung1b", "recv_messages_per_s", "raw_tcp"), ("1s", "rung1s", "recv_messages_per_s", "raw_sctp"))

# The ladder: (case of the levels, what the level is, the level it is read against, what it adds). The step of a level is its time a
# message less that of the level it is read against.
CHAIN = (
    ("mem", "memory: one copy of 1 KiB", None, ""),
    ("udp", "the kernel's UDP path, one datagram of 1044 B a message of the kernel", "mem", "the socket and the network stack, walked for every datagram"),
    ("udp-gso8", "+ UDP_SEGMENT, 8 datagrams a message of the kernel", "udp", "the sender's stack walked once for 8 datagrams"),
    ("udp-gso8-gro", "+ UDP_GRO", "udp-gso8", "the receiver's stack and queue walked once for them"),
    ("udp-gso62-gro", "+ 62 datagrams a message instead of 8", "udp-gso8-gro", "the same trips with the most that fits 64 KiB"),
    ("s-codec", "the protocol's header written and read, one thread a side", "udp-gso62-gro", "a header a datagram, a copy out of the receive slot, ids recorded by the consumer"),
    ("s-reliable", "+ reliability: the library's windows, confirmations, watermark", "s-codec", "keeping what was sent, finding duplicates, confirming, ending"),
    ("s-threads", "+ an application thread beside the protocol thread, both sides", "s-reliable", "rings between two threads"),
    ("s-old-calls", "+ what the single-message calls cost by their shape", "s-threads", "all bytes written and read, a mutex a message, a copy on send, an owned buffer on receive, events"),
    ("s-old-calls-datagram", "beside it: the clock read and the statistics added for every datagram", "s-old-calls",
     "not a step of the library, which reads the clock once a receive call and counts with plain stores"),
    ("c-base", "**the library at its defaults**, a smallest application (mdp_calls)", "s-old-calls", "everything else the library does"),
    ("c-claim-take", "**the library's batch calls**, a smallest application: claim(), commit(), completed(); take(), release()", "s-threads",
     "what the library does beside the stripped program's two threads"),
    ("p-batch-consume", "the batch calls under mdp_peer, which neither writes nor reads the payload", "c-claim-take",
     "ids stamped and checked, one clock read a batch, latency of one message in 64"),
    ("p-consume", "the library under mdp_peer, which neither writes nor reads the payload", "c-base", "another application: a generator, a consumer and an event thread with their own bookkeeping"),
    ("p-consume-histograms", "+ both histograms, as the sweeps and the quick set run", "p-consume", "latency and recovery measured per message"),
    ("p-writing", "mdp_peer writing and checking the payload", "p-consume", "the application's work on 1 KiB, both ends"),
    ("p-rr-consume", "request/response under mdp_peer, consuming (requests/s: two messages each)", "p-consume", "a message back for every message"),
)
SIZE_TEXT = {4096: "4 KiB", 8192: "8 KiB", 65536: "64 KiB", 1048576: "1 MiB"}
# What each row of the large messages copies, in times the message's size, by the calls it is made of: (the library's copy in, the placement, the copy out, linearize())
COPIES = {"a": (1, 1, 1, 0), "b": (1, 1, 0, 0), "c": (0, 1, 1, 0), "d": (0, 1, 0, 0), "e": (0, 1, 1, 0), "f": (0, 1, 0, 0), "g": (0, 1, 0, 1)}
GROUPS = (  # (groups of the cases, heading, what the rows are read against, the text under the heading)
    (("added",), "The stripped program: each thing added on its own", "s-reliable",
     "`raw_mdp`, one thread a side with the library's windows; one switch at a time. The step is against the row without it. `reading in place` takes a copy away, so its step is negative."),
    (("forms",), "The stripped program: thread forms", "s-threads",
     "An application thread and a protocol thread a side; the last rows add what the single-message calls cost by their shape. The step is against the plain two-thread form."),
    (("batch",), "The stripped program: batches, datagrams in flight, send slots", "s-reliable", "The step is against 62 datagrams a message, 8 messages a call, 2048 in flight, 8192 slots."),
)
LIBRARY_GROUPS = (
    (("library",), "The library under mdp_peer, 4096 open", "p-consume", "Defaults of the library (both histograms off)."),
    (("batch-api",), "The batch calls under mdp_peer (--api batch), 4096 open", "p-batch-consume", "Defaults of the library but for the setting a row names."),
    (("window",), "Messages open, and more CPUs", "p-consume", "The base has 4096 open on four CPUs."),
    (("further",), "Settings that go further, and another allocator", "p-consume",
     "The allocator is the meson option of `mdp-bench`."),
    (("offloads",), "Segmentation and coalescing off", "p-consume", ""),
    (("keys",), "Single settings", "p-consume",
     "Each alone against the defaults. The takes that chose the defaults are of other conditions: [`results/build-pair/quick-set/data-path-options/`](../build-pair/quick-set/data-path-options/)."),
)


# ------------------------------------------------------------------------------------------------------------------ numbers

def millions(x):
    if x >= 1e6:
        return "%.2f M" % (x / 1e6)
    return "%.3f M" % (x / 1e6) if x >= 1e4 else "%.0f" % x


def gbps(x):
    return "%.2f" % (x / 1e9)


G = 1e9  # the programs report GB/s; the rows hold bytes a second


def pct(x):
    return "%.0f %%" % (x * 100) if x >= 0.095 else "%.1f %%" % (x * 100)


def ratio(num, den):
    return pct(num / den) if den else "-"


def ns(x):
    if x is None:
        return "-"
    return "%.0f" % x if x >= 10 else "%.1f" % x


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"] + ["| " + " | ".join(r) + " |" for r in rows] + [""]


def median_of(runs, key):
    values = [r[key] for r in runs if r.get(key) is not None]
    return statistics.median(values) if values else None


def thread_name(name):
    """raw_mdp's thread names and the "side/thread" of the others, as one wording."""
    if "/" in name:
        side, thread = name.split("/", 1)
        return "%s %s" % (side, thread)
    side, thread = name.split("-", 1)
    return "%s %s" % ({"tx": "sender", "rx": "receiver"}[side], thread)


# Cases of the committed take whose settings the library no longer has: their rows keep the numbers and say so.
SETTING_REMOVED = frozenset(("c-keys-tcmalloc", "p-keys", "p-keys-tcmalloc", "p-keys-tcmalloc-writing", "p-keys-tcmalloc-rr", "p-window-map",
                             "p-clock-datagram", "p-no-peer-counters", "p-wait-short", "p-wait-round", "p-wait-sleep"))


class Level:
    """One case of the levels: the medians of its rounds."""

    def __init__(self, case):
        self.key, self.kind = case["key"], case["kind"]
        self.label = case["label"].replace("today's calls", "the single-message calls")
        if self.key in SETTING_REMOVED:
            self.label += " *(a setting the library no longer has)*"
        self.runs, self.failed = case["runs"], case.get("failed", [])
        if not self.runs:
            self.rate = self.ns = None
            return
        rates = [r["rate"] for r in self.runs]
        self.rate, self.least, self.most = statistics.median(rates), min(rates), max(rates)
        self.ns = 1e9 / self.rate
        self.send, self.recv = median_of(self.runs, "send_ns"), median_of(self.runs, "recv_ns")
        names = {n for r in self.runs for n in r.get("threads", {})}
        self.threads = {}
        for n in sorted(names):
            values = [r["threads"][n] for r in self.runs if n in r.get("threads", {})]
            self.threads[n] = statistics.median([v["ns"] if isinstance(v, dict) else v for v in values])

    def rate_text(self):
        if self.rate is None:
            return "not taken"
        return "%s (%s..%s)" % (millions(self.rate), millions(self.least).replace(" M", ""), millions(self.most).replace(" M", ""))

    def cpu_text(self):
        return "-" if self.rate is None else "%s / %s" % (ns(self.send), ns(self.recv))

    def busiest(self):
        if self.rate is None or not self.threads:
            return "-"
        name, value = max(self.threads.items(), key=lambda kv: kv[1])
        return "%s %s" % (thread_name(name), ns(value))

    def all_once(self):
        """True, False, or None where the program does not say."""
        said = [r["all_once"] for r in self.runs if "all_once" in r and r.get("checked", True)]
        return all(said) if said else None


class Missing(Level):
    def __init__(self, key):
        super().__init__({"key": key, "label": key, "kind": "none", "runs": []})


def levels_of(doc):
    return {c["key"]: Level(c) for c in doc["cases"]}


def get(levels, key):
    return levels.get(key) or Missing(key)


def step(level, base):
    if level is None or base is None or level.ns is None or base.ns is None:
        return "-"
    return "%+d" % round(level.ns - base.ns)


def marked(level, base):
    """The step of a table: `~` where the least..most of the two rows overlap, so it is not told from the spread of the rounds."""
    text = step(level, base)
    if text != "-" and level.least <= base.most and base.least <= level.most:
        text += " ~"
    return text


def verdict(level):
    """What a row's label has to say beside its name: messages not delivered once, and the bytes the library had to send again."""
    if level.rate is None:
        return ""
    text = "" if level.all_once() is not False else " **NOT every message once**"
    shares = [r["resent_share"] for r in level.runs if "resent_share" in r]
    if shares and statistics.median(shares) >= RESENT_SAID:
        text += " (%.1f %% of the bytes sent again)" % (100 * statistics.median(shares))
    return text


# ------------------------------------------------------------------------------------------------------------------ the top

def summary(levels):
    rows, number = [], {}
    for key, what, base, paid in CHAIN:
        level = get(levels, key)
        number[key] = len(number) + 1
        cost = "-"
        if base:
            cost = marked(level, get(levels, base))
            if cost != "-" and number.get(base) != number[key] - 1:
                cost += " over %d" % number[base]
        rows.append([str(number[key]), what + verdict(level), level.rate_text(), ns(level.ns), cost, paid,
                     level.cpu_text(), level.busiest(), ratio(level.rate, LINE) if level.rate and key != "mem" else "-"])
    out = ["## The ladder at 1 KiB, bottom to top", "",
           "One sender and one receiver. **ns a message** is the time between two messages at that rate (what the slowest stage of the path spends on one); **step** is that time less the "
           "time of the level it is read against (the one above it in the table unless a number says otherwise), so a negative step is time saved. **`~` after a step**, here and below: the "
           "least..most of the two rows overlap, so the step is not told from the spread of the rounds. **CPU** is what both sides spend on a "
           "message, sender / receiver, all their threads; **busiest** the thread that spends most. The reference line (**Of 6 M**) is %s messages of 1 KiB a second between one pair, %.0f ns a message: a goal the data path was built towards, not a limit of the host ([memory-ceiling.md](memory-ceiling.md))." % (millions(LINE), 1e9 / LINE), ""]
    out += table(["#", "Level", "Messages/s (least..most)", "ns a message", "Step, ns", "What the step pays for", "CPU ns, sender / receiver", "Busiest thread, ns", "Of 6 M"], rows)
    return out


def account(levels):
    """The step from the kernel's path to the library in four parts, from the rates of the levels."""
    keys = ("udp-gso62-gro", "s-reliable", "s-threads", "s-old-calls", "c-base")
    found = [get(levels, k) for k in keys]
    if any(f.ns is None for f in found):
        return []
    kernel, reliable, threads, shaped, library = (f.ns for f in found)
    return ["**The %.0f ns a message of the library at its defaults** (smallest application): %.0f the kernel's path; %+.0f the header, a copy and reliability (one thread a side); "
            "%+.0f two threads a side instead of one; %+.0f what the single-message calls cost by their shape; **%+.0f that the stripped program "
            "does not reproduce**: what the library does beyond all of the above. The busiest thread of that row: %s ns on CPU a message (the profile below says where the receiver's engine "
            "spends its time)." % (library, kernel, reliable - kernel, threads - reliable, shaped - threads, library - shaped, found[-1].busiest())]


# ------------------------------------------------------------------------------------------------------------------ the profile

def profile_split():
    sys.path.insert(0, str(BENCH / "tools/profile"))
    import cost_split
    tap = cost_split.tap_of(str(PROFILE / "tap.json"), TAP_POINT)
    rate, threads, rows, _ = cost_split.split(str(PROFILE), tap)
    return cost_split, tap, rate, threads, rows


def bucket(level, thread, name):
    values = [r["threads"][thread][name] for r in level.runs if thread in r.get("threads", {})]
    return statistics.median(values) if values else None


def profile_section(levels):
    if not (PROFILE / "profile.json").exists() or not (PROFILE / "tap.json").exists():
        return ["## Where the library's time goes", "", "No profile is committed.", ""]
    cost_split, tap, rate, threads, rows = profile_split()
    lib = rows[("resp", "mdp-engine")]
    plain, two = get(levels, "s-reliable"), get(levels, "s-threads")

    def of(*names):
        return sum(lib.get(n, 0.0) for n in names)

    def adding(key):
        s = step(get(levels, key), plain)
        return "-" if s == "-" else "adding it alone costs the stripped program %s ns" % s

    stripped = (lambda *names: "%s ns (its receiving protocol thread)" % ns(sum(bucket(two, "rx-protocol", n) or 0.0 for n in names))) if two.rate else (lambda *names: "-")
    parts = [
        ("inside `recvmmsg` and `sendmmsg`", of("kernel: sendmmsg and recvmmsg"), stripped("recv")),
        ("parsing, windows and ids, confirmations", of("datagrams: parse, build, hand over", "containers and lookups", "confirmations"), stripped("handle", "confirm")),
        ("copies", of("copies"), "in the figure above (it copies each block once)"),
        ("mutexes: taking them and waiting for a held one", of("lock and unlock", "off CPU: waiting for a mutex"), adding("s-lock") + " (a mutex nobody else holds)"),
        ("allocation, free, shared ownership", of("allocation and free", "shared_ptr counts"), adding("s-heap")),
        ("clock reads", of("clock reads"), adding("s-clock")),
        ("statistics", of("statistics"), adding("s-stats")),
        ("signalling a waiting thread (user side)", of("wake-ups and waits"), adding("s-events") + " (an event a message)"),
        ("the queues to and from the application's threads", of("queues between threads"), "in the figure above (rings between two threads)"),
        ("looking for work when there was none (spinning)", of("idle: looking for work"), "its threads spin"),
        ("**not accounted for**: the kernel beside those two calls (futex, wake-ups, context switches, page faults)", of("kernel: the rest"), "its threads spin: none"),
        ("**not accounted for**: library code that no rule names, and the application's on this thread", of("library calls: other", "the application"), "-"),
    ]
    total = lib["on CPU or waiting for a mutex"]
    out = ["## Where the library's time goes: the engine of the receiving side", "",
           "A profile of the library's row under `mdp_peer` (one way, consuming, 4096 open, defaults), published in "
           "[`results/profiles/%s`](../profiles/%s/command.txt), taken with perf on a build with symbols at **%s** messages a second "
           "(%.0f ns a message); the waits for mutexes and the time inside the two kernel calls are from further runs with a tap on the calls. The table is of the engine of the receiver "
           "(`mdp-engine` of the responder, the one thread that receives datagrams and sends the confirmations), %s; beside each part of its time, what the stripped program says of the same work." % (
               PROFILE.name, PROFILE.name, millions(rate), 1e9 / rate,
               "which spends more on a message than any other thread" if total == max(r["on CPU or waiting for a mutex"] for k, r in rows.items() if k != "all")
               else "which is **not** the thread that spends most on a message in this take"), ""]
    out += table(["Part of the thread's time", "Library, ns a message", "The stripped program"], [[w, ns(v), s] for w, v, s in parts]
                 + [["**the thread, on CPU or waiting for a mutex**", "**%s**" % ns(total), "%s ns busy" % ns(two.threads.get("rx-protocol") if two.rate else None)]])
    rest = 1e9 / rate - total
    out += ["Of the %.0f ns between two messages the thread is on CPU or waiting for a mutex for %.0f; **%.0f are not accounted for**: idle, or waiting for something that is not a mutex "
            "(datagrams to arrive, the other threads)." % (1e9 / rate, total, max(0.0, rest)) if rest >= 0 else
            "The thread's time (%.0f ns) exceeds the time between two messages (%.0f): the two are of different runs, and the difference is not accounted for." % (total, 1e9 / rate), "",
            "Every thread of both processes, by the same rules (`tools/profile/cost_split.py`):", ""]
    text = cost_split.render(rate, threads, rows, tap).split("\n")
    out += [line for line in text[2:]]
    return out


# ------------------------------------------------------------------------------------------------------------------ the calls

def parameter_names(rest):
    """The names of the parameters of a declaration, `rest` being what follows its first "("."""
    depth, parameters, current = 0, [], ""
    for c in rest:
        if c in "(<{":
            depth += 1
        elif c in ")>}":
            if c == ")" and depth == 0:
                break
            depth -= 1
        if c == "," and depth == 0:
            parameters.append(current)
            current = ""
        else:
            current += c
    parameters.append(current)
    return [p.split("=")[0].split()[-1] for p in parameters if p.strip()]


def statements_of(body):
    body = re.sub(r"/\*.*?\*/", " ", body, flags=re.S)
    body = re.sub(r"//[^\n]*", " ", body)
    for statement in body.split(";"):
        statement = " ".join(statement.split())
        if statement and "= delete" not in statement and "(" in statement:
            yield statement


def at_commit(commit, *args):
    """The output of git in the mdp source tree about `commit`."""
    source = mdp_tree.require_source()
    p = subprocess.run(["git", "-C", source] + [a.replace("{}", commit) for a in args], capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit("ladder_page: mdp has no commit %s: %s" % (commit[:12], p.stderr.strip()))
    return p.stdout


def taken_at():
    return json.loads(LEVELS.read_text())["revisions"]["mdp"][:40]


def declared(commit=None):
    """The public member functions of the classes of the interface and its free functions as "name(parameter names)", the keys mdp_calls uses:
    those of mdp::context bare, those of the batch objects after the class (without constructors and the assignments; a conversion
    operator is named "operator bool"). Read from the headers of `commit` (default: the commit of the levels' take)."""
    commit = commit or taken_at()
    headers = {h: at_commit(commit, "show", "{}:%s/%s" % (HEADERS, h)) for h in {c[0] for c in CLASSES} | {f[0] for f in FREE}}
    out = []
    for header, cls, prefix in CLASSES:
        body = headers[header]
        body = body[body.index("class %s\n" % cls):]
        body = body[body.index("public:") + len("public:"):body.index("private:")]
        for statement in statements_of(body):
            head, rest = statement.split("(", 1)
            tokens = head.split()
            name = "operator " + tokens[-1] if len(tokens) > 1 and tokens[-2] == "operator" else tokens[-1]
            if prefix and (name == cls or (name.startswith("operator") and name.endswith("="))):
                continue
            out.append("%s%s(%s)" % (prefix, name, ", ".join(parameter_names(rest))))
    for header, name in FREE:
        text = headers[header]
        text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
        found = [st for st in statements_of(text) if re.search(r"(^|\s)%s\(" % name, st) and not st.startswith("class ") and "{" not in st.split("(")[0]]
        out.append("%s(%s)" % (name, ", ".join(parameter_names(found[0].split("(", 1)[1]))))
    return out


def measured_functions(doc):
    out = {row["function"] for row in doc.get("idle", [])}
    for case in doc["cases"]:
        if case["kind"] == "calls" and case["runs"]:
            out |= set(case["runs"][0]["functions"].split("|"))
    return out


def calls_per_message(level):
    sides = []
    for side in ("sender", "receiver"):
        names = sorted({n for r in level.runs for n in r["calls"][side]})
        sides.append(", ".join("%s %.2g" % (n, statistics.median([r["calls"][side].get(n, 0.0) for r in level.runs])) for n in names))
    return " / ".join(sides)


def api_section(doc, levels):
    base = get(levels, "c-base")
    rows = []
    for case in doc["cases"]:
        if case["kind"] != "calls" or case["group"] != "api":
            continue
        level = levels[case["key"]]
        app = "-" if level.rate is None else "%s / %s" % (ns(level.threads.get("sender/app")), ns(level.threads.get("receiver/app")))
        rows.append([level.label + verdict(level), level.rate_text(), "-" if case["key"] == "c-base" else marked(level, base), level.cpu_text(), app,
                     calls_per_message(level) if level.rate else "-", ratio(level.rate, LINE) if level.rate else "-"])
    out = ["## Every API of the library, and what it costs", "",
           "**On the data path** (`mdp_calls`: two processes, 1 KiB one way, 4096 messages not completed, every message delivered once; each row changes one thing of the first). "
           "No API is the default one: which to use is the application's decision, and each is read against the same line.", ""]
    out += table(["What the application calls", "Messages/s (least..most)", "Step, ns", "CPU ns, sender / receiver", "of it the application's threads", "Calls a message, sender / receiver", "Of 6 M"], rows)
    out += ["**Beside the data path** (`mdp_calls --idle`: one call at a time on a context with one connected peer and no traffic; the median of %d takes):" % doc["rounds"], ""]
    out += table(["`mdp::context` and the batch objects", "ns a call", "With"], [["`%s`" % r["function"], ns(r["ns"]), r["note"] or "-"] for r in doc.get("idle", [])])
    out += ["The hooks of the configuration: `filter` is the row above; `on_error`, `on_peer_evicted`, `on_peer_restarted` and `mtu_source` are called on events and are not on the data "
            "path, **not measured**. The functions of `config` and the free functions (`resolve`, `to_string`) are setup, not measured.", ""]
    return out


def large_points(doc):
    """The points of the large messages: [(size, block, [(row letter, level)])], in the order of the take."""
    points = {}
    for case in doc["cases"]:
        if case["group"] != "large":
            continue
        _, _, size, block, row = case["key"].split("-")
        points.setdefault((int(size), int(block)), []).append((row, Level(case)))
    return [(size, block, rows) for (size, block), rows in points.items()]


def copies_text(level):
    """The bytes the library copied a message, by the calls, as times the message's size: in / placed / out / linearized."""
    size = level.runs[0]["size"]
    parts = []
    for key in ("in", "placed", "out", "linearized"):
        values = [r["copies"][key] / size for r in level.runs]
        parts.append("%.2f" % statistics.median(values))
    return " / ".join(parts)


def check_large(doc):
    """The copies of every row of the large messages are the ones of its calls (COPIES), in every run."""
    bad = []
    for size, block, rows in large_points(doc):
        for row, level in rows:
            for run in level.runs:
                got = tuple(round(run["copies"][k] / run["size"], 2) for k in ("in", "placed", "out", "linearized"))
                if got != tuple(float(c) for c in COPIES[row]) or run["size"] != size:
                    bad.append("%s: %s, expected %s" % (level.key, got, COPIES[row]))
    return bad


def large_section(doc, memory):
    points = large_points(doc)
    if not points:
        return []
    memory = memory_page.Memory(memory) if memory else None
    out = ["## Messages of 4 KiB and more, through every call", "",
           "`mdp_calls --size S --block B`: two processes over the loopback, one way, %d rounds of %g s; the messages open at a time are by size (`LARGE` of "
           "`tools/bench/ladder_levels.py`; in each point's `--window`). **Copies** are what the library copied a message, from its own statistics (`copies.*`), as times the message's size: "
           "the copy in of `send()` / the placement of each received datagram into a block / the copy out of `receive()` / `linearize()`. A row whose copies are not the ones of its "
           "calls fails the take and `tools/results/ladder_page.py --check`. **Step** is the time between two messages less that of row a of the point. **Of one copy** is the step over the time "
           "one thread takes to copy a message of this size through 256 MiB (the memory rung, `raw_mem copy`; not taken at 8 KiB)." % (
               doc["rounds"], doc["seconds"]), ""]
    for size, block, rows in points:
        base = dict(rows)["a"]
        cell = memory.cells.get("dram-copy-%d-t1" % size) if memory else None
        copy_ns = 1e9 / cell.rate_median if cell and cell.rate_median else None
        window = rows[0][1].runs[0]["command"][rows[0][1].runs[0]["command"].index("--window") + 1] if rows[0][1].runs else "?"
        out += ["### %s, block size %s (%s, %s messages open)" % (SIZE_TEXT[size], SIZE_TEXT[block], "one datagram" if size <= block else "%d blocks" % (size // block), window), ""]
        lines = []
        for row, level in rows:
            gb = "-" if level.rate is None else gbps(level.rate * size)
            step_text = "-" if row == "a" else marked(level, base)
            of_copy = "-"
            if copy_ns and row != "a" and level.ns is not None and base.ns is not None:
                of_copy = "%+.2f" % ((level.ns - base.ns) / copy_ns)
            lines.append([row, level.label + verdict(level), level.rate_text(), gb, ns(level.ns), step_text, of_copy, copies_text(level) if level.rate else "-", level.cpu_text(), level.busiest()])
        out += table(["Row", "Calls", "Messages/s (least..most)", "GB/s", "ns a message", "Step, ns", "Of one copy (%s)" % ("%.0f ns" % copy_ns if copy_ns else "not taken"),
                      "Copies: in / placed / out / linearized", "CPU ns, sender / receiver", "Busiest thread, ns"], lines)
    return out


# ------------------------------------------------------------------------------------------------------------------ the detail

def group_cases(doc, names):
    return [c for c in doc["cases"] if c["group"] in names]


def group_section(doc, levels, names, title, base_key, text):
    base = get(levels, base_key)
    rows = []
    for case in group_cases(doc, names):
        level = levels[case["key"]]
        rows.append([level.label + verdict(level), level.rate_text(), ns(level.ns), "-" if case["key"] == base_key else marked(level, base), level.cpu_text(), level.busiest()])
    if not rows:
        return []
    first = [] if any(c["key"] == base_key for c in group_cases(doc, names)) else \
        [["*read against:* " + base.label, base.rate_text(), ns(base.ns), "-", base.cpu_text(), base.busiest()]]
    return ["## %s" % title, ""] + ([text, ""] if text else []) + table(
        ["What", "Messages/s (least..most)", "ns a message", "Step, ns", "CPU ns, sender / receiver", "Busiest thread, ns"], first + rows)


def loss_section(doc, levels):
    def med(level, key):
        # the counts are of the whole run, the warm-up and the drain included, over the messages it delivered
        values = [1e6 * r["loss"][key] / max(1, r["delivered"]) for r in level.runs if r.get("delivered")]
        if not values:
            return "-"
        v = statistics.median(values)
        return "%.0f" % v if v >= 10 or v == 0 else "%.1f" % v

    out = []
    for names, title, text in (
            (("loss",), "The stripped program under loss", "Datagrams dropped by the receiver; the timer is 200 ms. Counts are per million messages delivered."),
            (("slow",), "The stripped program with a slow consumer", "The consumer takes 300 ns a message (it alone would give 3.33 M). Counts are per million messages delivered.")):
        rows = []
        for case in group_cases(doc, names):
            level = levels[case["key"]]
            once = {True: "yes", False: "**NO**", None: "-"}[level.all_once()]
            rows.append([level.label, level.rate_text(), med(level, "injected"), med(level, "resent_by_timer"), med(level, "resent_early"), med(level, "delivery_ring_full"), once])
        if rows:
            out += ["## %s" % title, "", text, ""] + table(
                ["What", "Messages/s (least..most)", "Dropped on purpose", "Sent again by the timer", "Sent again early", "Dropped at a full ring", "Every id once"], rows)
    return out


def repair_section(doc, levels):
    def med(level, key):
        values = [1e6 * r["repair"][key] / max(1, r["delivered"]) for r in level.runs if r.get("delivered")]
        if not values:
            return "-"
        v = statistics.median(values)
        return "%.0f" % v if v >= 10 or v == 0 else "%.1f" % v

    rows = []
    for case in group_cases(doc, ("repair",)):
        level = levels[case["key"]]
        once = {True: "yes", False: "**NO**", None: "-"}[level.all_once()]
        rows.append([level.label, level.rate_text(), med(level, "injected"), med(level, "resent"), med(level, "resent_early"), med(level, "queue_full"), once])
    if not rows:
        return []
    return ["## The library under loss and with a slow consumer", "",
            "`mdp_calls` as in the table of the APIs, defaults unless the row says otherwise; the rows with loss have the receiver's packet filter. Counts are per million messages delivered, "
            "of the whole run.", ""] + table(
        ["What", "Messages/s (least..most)", "Dropped on purpose", "Sent again", "of it early", "Dropped at a full queue", "Every id once"], rows)


def raw_section(doc, levels):
    rows = []
    for case in group_cases(doc, ("raw",)):
        level = levels[case["key"]]
        loss = median_of(level.runs, "loss_percent")
        rows.append([level.label, level.rate_text(), ns(level.ns), level.cpu_text(), "-" if loss is None else "%.2f %%" % loss,
                     ratio(level.rate, mb.rate(1024, mb.CONSUME_ONLY_TRAFFIC)) if level.rate else "-"])
    return ["## The raw level at 1 KiB, all of it", "",
            "`raw_mmsg` with datagrams of 1044 B (what the library sends for 1 KiB), `raw_tcp`, `raw_sctp` and the baselines with 1024 B of payload; rates count datagrams (1 KiB each) or "
            "messages. CPU is the busy time of the side's CPU, the loopback's softirq included, the receiver's from a second run with a blocking receive. **Of the model**: over the ceiling "
            "of the memory bus at 1 KiB, %s (`tools/results/memory_bound.py`). The baselines here run at their default flags, without the tuning of [the competitors](#the-library-against-the-competitors)." % millions(mb.rate(1024, mb.CONSUME_ONLY_TRAFFIC)), ""] + table(
                ["What", "Messages/s (least..most)", "ns a message", "CPU ns, sender / receiver", "Loss", "Of the model"], rows)


# The examples of the library, run as they are in the build of the version (the side `examples` of the take; the take holds the sides of
# earlier builds as well). The cases and their programs are the ones of tools/bench/ladder_examples.py: name, the example's folder, the two
# processes (asking side, answering side), the payload an operation moves, what an operation is.
SIDE = "examples"
EXAMPLE_CASES = (  # key, example folder, (asking side, answering side), payload bytes of an operation, the operation
    ("echo", "echo", ("client", "server"), 0, "a message sent and its echo received, one at a time"),
    ("stream", "stream", ("source", "sink"), 1024, "a message of 1 KiB, 62 to a call"),
    ("blockfile", "blockfile", ("client", "server"), 4096, "a read or a write of a block of 4 KiB, 4 connections of 128 outstanding, 70 % reads"),
    ("blockfile-32", "blockfile", ("client", "server"), 4096, "a read or a write of a block of 4 KiB, 4 connections of 32 outstanding (a lighter load)"),
    ("blockfile-two", "blockfile", ("client", "server"), 4096, "as `blockfile`, two servers with a client each at the same time; the rate is the sum, the CPU that of the first pair"),
    ("blockfile-simple", "blockfile", ("client", "server"), 4096, "as `blockfile`, the server on `receive()` and `send()` (`blockfile_server_simple`) and the client on the batch calls"),
    ("filecopy", "filecopy", ("source", "sink"), 1 << 20, "a message of 1 MiB, 256 blocks of 4 KiB: read from a file on a tmpfs into the claimed blocks and written by the sink to /dev/null from the views' blocks"),
)
NOT_RUN = {"chat": "interactive: a terminal screen and typed lines, no load"}


def examples_doc():
    return json.loads(EXAMPLES.read_text()) if EXAMPLES.exists() else None


def example_runs(doc, key, side=SIDE):
    for c in doc["cases"]:
        if c["key"] == key and c["side"] == side:
            return c
    return None


def examples_of(commit):
    """The folders of examples/ that build a program at `commit` (common/ is the shared boilerplate, not an example)."""
    files = at_commit(commit, "ls-tree", "-r", "--name-only", "{}", "examples/").split()
    return {f.split("/")[1] for f in files if f.count("/") == 2 and f.endswith("/meson.build")} - {"common"}


def check_examples(doc, folders=None):
    """The examples without a case, the cases without a program, and the cases that were not taken."""
    if doc is None:
        return ["%s is not there (tools/bench/ladder.py take --rungs e)" % EXAMPLES]
    if folders is None:
        folders = examples_of(doc["sides"][SIDE]["mdp"][:40])
    covered = {folder for _, folder, _, _, _ in EXAMPLE_CASES} | set(NOT_RUN)
    problems = ["example `%s` has no case" % f for f in sorted(folders - covered)] + ["case for `%s`, which is not an example" % f for f in sorted(covered - folders)]
    for key, _, _, _, _ in EXAMPLE_CASES:
        cell = example_runs(doc, key)
        if cell is None or not cell["runs"]:
            problems.append("case `%s` was not taken" % key)
        elif not all(r.get("exit") == 0 for r in cell["runs"]):
            problems.append("case `%s`: a run did not end well" % key)
    return problems


def per_second(x):
    """An operations-a-second figure of the examples, which run from ten thousand a second (echo) to millions."""
    return "%.2f M" % (x / 1e6) if x >= 1e6 else "%.1f k" % (x / 1e3)


def example_level(cell, label):
    return Level({"key": cell["key"], "label": label, "kind": "example", "runs": [{"rate": r["rate"]} for r in cell["runs"]]})


def examples_section(doc):
    if doc is None:
        return []
    place = doc["placement"]
    out = ["## The examples of the library", "",
           "`echo`, `stream`, `blockfile` and `filecopy` of [`mdp/examples`](../../../mdp/examples/README.md) run as they are against each other on the loopback (commit `%s` of mdp; every run with its command in "
           "[`examples.json`](../ladder/examples.json), side `%s`). **Conditions** (not those of the levels above: these are whole programs): the answering side (the echo server, the stream sink, the "
           "blockfile server) on CPUs %s, the asking side on %s (the blockfile client, which runs a context and two threads for each of its connections, on %s); the block file of 64 MiB and the file of "
           "4 GiB that `filecopy` reads are on a tmpfs (checked before every run: no drive is read or written; the sink of `filecopy` writes to /dev/null); a rest of %g s before every run; %d rounds, the "
           "figure is the median with the least and the most; the CPU window is the run less %g s at each end. **CPU** is what all the threads of the process spend on one operation, the asking side / the "
           "answering side; **new** is the calls of `operator new` an operation makes, which leaves out what is allocated once." % (
               doc["sides"][SIDE]["mdp"][:12], SIDE, place["receiving_side_cpus"], place["sending_side_cpus"], place["blockfile_client_cpus"], place["rest_s"], doc["rounds"], place["trim_s"]), ""]
    rows = []
    for key, folder, procs, payload, what in EXAMPLE_CASES:
        cell = example_runs(doc, key)
        if not (cell and cell["runs"]):
            continue
        runs = cell["runs"]
        level = example_level(cell, key)
        cpu = [statistics.median(r["cpu_ns"][p] for r in runs) for p in procs]
        say = "-"
        if folder == "blockfile":
            say = "%s / %s" % (ns(statistics.median(r["client"]["read"]["p50_us"] for r in runs)) + " us", ns(statistics.median(r["client"]["read"]["p99_us"] for r in runs)) + " us")
        counted = cell.get("allocations")
        new = "-" if not counted else " / ".join("~0" if abs(counted["per_operation"][p]) < 0.001 else "%.2g" % counted["per_operation"][p] for p in ("client", "server"))
        rows.append(["`%s`" % key, what, "%s (%s..%s)" % (per_second(level.rate), per_second(level.least), per_second(level.most)),
                     "%.2f" % (level.rate * payload / 1e9) if payload else "-", say, "%s / %s" % (ns(cpu[0]), ns(cpu[1])), new])
    out += table(["Case", "One operation", "Operations/s (least..most)", "Payload GB/s", "Read latency p50 / p99", "CPU ns, asking / answering", "New, asking / answering"], rows)
    echo = [r["rate"] for c in doc["cases"] if c["key"] == "echo" and c["side"] == SIDE for r in c["runs"]]
    if echo and max(echo) > 1.5 * min(echo):
        out += ["`echo` runs at two speeds on this host: its runs span %s to %s round trips a second." % (per_second(min(echo)), per_second(max(echo))), ""]
    failed = [(c["key"], f["round"], " ".join(f["why"].split())[:160]) for c in doc["cases"] if c["side"] == SIDE for f in c.get("failed", [])]
    if failed:
        out += ["**Runs that failed** (the row is of the rounds that did not):", ""] + ["* `%s`, round %d: %s" % f for f in failed] + [""]
    out += ["`chat` is not run: %s." % NOT_RUN["chat"], ""]
    return out


def competitors_doc():
    return json.loads(competitors_page.TAKE.read_text()) if competitors_page.TAKE.exists() else None


def pairs_section():
    if not PAIRS.exists():
        return []
    doc = json.loads(PAIRS.read_text())
    rows = []
    for r in doc["runs"]:
        totals = r["msgs_per_s"]
        rows.append([{"pairs": "independent pairs", "fanin": "senders into one receiver"}[r["shape"]], str(r["n"]),
                     "%s (%s..%s)" % (millions(statistics.median(totals)), millions(min(totals)).replace(" M", ""), millions(max(totals)).replace(" M", "")),
                     "%.2g %%" % (100 * max(r["retransmitted_bytes_share"]))])
    return ["## Many connections: totals, under other conditions", "",
            "**Not comparable with the rows above**: sums over many processes, nothing pinned (%d CPUs of the host), 5 s windows, `mdp_peer` consuming, 4096 open a pair or 1024 a "
            "sender into one receiver (`tools/profile/probe_pairs.py`, `--config %s`)." % (doc["cpus"], doc.get("config", "?")), ""] + table(
                ["Shape", "N", "Messages/s in all (least..most)", "Bytes sent again, largest share"], rows)


class Row:
    def __init__(self, rung, what, rate, gb, cpu, model_rate, note="", model_text=None):
        self.rung, self.what, self.rate, self.gb, self.cpu, self.model_rate, self.note, self.model_text = rung, what, rate, gb, cpu, model_rate, note, model_text

    def line(self, above_text):
        return "| %s | %s | %s | %s | %s | %s | %s |" % (self.rung, self.what, millions(self.rate), gbps(self.gb), self.cpu, above_text,
                                                       self.model_text or ratio(self.rate, self.model_rate))


def res(entry):
    return entry["result"]


def cores(x):
    return "%.2f" % x


def table_for(take, doc, size, memory=None):
    """The rows of a message size other than 1 KiB: [(key, Row, key of the row it is a fraction of)]. The library's rows are those of the levels whose runs
    sent messages of `size` bytes."""
    s = str(size)
    model4 = mb.rate(size, mb.CONSUME_ONLY_TRAFFIC)
    rows = []

    def add(key, row, above=None):
        rows.append((key, row, above))
    r0 = take.get("rung0", {}).get(s)
    if r0:
        one = res(r0["memory_1"])
        add("0m1", Row("0", "memory, one copy by one thread (pool 256 MiB per side)", one["blocks_per_s"], one["blocks_per_s"] * size, "1.00", model4,
                       "of the model: the bus traffic of its copies over the peak, and the rate over the best copy of this size by any number of threads" if memory else
                       "the ceiling of a datagram's one copy in each of two threads", model_text=memory_page.of_the_model(memory, size, one["blocks_per_s"]) if memory else None))
        best_t, best = max(((t, res(v)) for t, v in r0["memory_threads"].items()), key=lambda kv: kv[1]["blocks_per_s"])
        add("0mT", Row("0", "memory, %s threads copying, two copies per datagram" % best_t, best["blocks_per_s"] / 2, best["blocks_per_s"] / 2 * size, best_t + ".00", model4,
                       "the memory-bound ceiling of a datagram rate"))
        c1 = res(r0["cache_1"])
        add("0c1", Row("0", "cache, one copy by one thread (pool 128 KiB per side)", c1["blocks_per_s"], c1["blocks_per_s"] * size, "1.00", model4,
                       "what the copies cost when the data stays in cache, as a kernel's packet buffers do",
                       model_text=memory_page.of_the_model(memory, size, c1["blocks_per_s"], in_cache=True) if memory else None))
    for rung, key, field, label in RAW:
        c = take.get(key, {}).get(s)
        if not c:
            continue
        spin, wait = res(c["spin"]), res(c["wait"])
        cpu = "%s / %s" % (cores(spin["cpu_busy"]["send"]["busy_cores"]), cores(wait["cpu_busy"]["recv"]["busy_cores"]))
        note = "loss %.2f %%" % (100 * spin.get("lost_in_window", 0) / max(1, spin["window"].get("send_datagrams", 1))) if rung == "1a" else ""
        add(rung + "1", Row(rung, "%s, 1 sender + 1 receiver thread" % label, spin["rates"][field], spin["rates"]["recv_payload_gbytes_per_s"] * G, cpu, model4, note), "0m1")
        cell = max(c["grid"].items(), key=lambda kv: res(kv[1])["rates"][field])
        g = res(cell[1])
        sx, rx = cell[0].split("x")
        if rung == "1a":
            for name, what in (("gso", "UDP_SEGMENT: 8 datagrams a message, cut by the kernel"), ("gso_gro", "UDP_SEGMENT and UDP_GRO: cut by the sender's kernel, coalesced at the receiver's")):
                if name in c:
                    r = res(c[name])
                    add("1a" + name, Row(rung, "%s, %s (1 + 1 threads)" % (label, what), r["rates"][field], r["rates"]["recv_payload_gbytes_per_s"] * G,
                                         "%s / %s" % (cores(r["cpu_busy"]["send"]["busy_cores"]), cores(res(c["wait"])["cpu_busy"]["recv"]["busy_cores"])), model4), "0m1")
        add(rung + "g", Row(rung, "%s, best of the grid: %s senders + %s receivers" % (label, sx, rx), g["rates"][field], g["rates"]["recv_payload_gbytes_per_s"] * G,
                            "%s / %s" % (cores(g["cpu_busy"]["send"]["busy_cores"]), cores(g["cpu_busy"]["recv"]["busy_cores"])), model4,
                            "loss %.2f %%" % (100 * g.get("lost_in_window", 0) / max(1, g["window"].get("send_datagrams", 1))) if rung == "1a" else ""), "0mT")
    ip = take.get("rung1i", {}).get(s)
    if ip:
        for proto, what, note in (("iperf3_tcp", "iperf3 TCP, `-N`", "one write per message"),
                                  ("iperf3_sctp", "iperf3 SCTP, `-w 4M` (the raw program's window)", "one send per message"),
                                  ("iperf3_sctp_default", "iperf3 SCTP, iperf3's own defaults", "the kernel's buffers: the receiver drops and the sender waits out a retransmission timer"),
                                  ("tcp", "iperf2 TCP", "one write per message"),
                                  ("udp", "iperf2 UDP", "iperf2 does one write or send per message; its UDP client sleeps between bursts (strace: clock_nanosleep)")):
            if proto in ip:
                r = res(ip[proto])
                add("1i" + proto, Row("1i", "%s, one stream (separate evidence; whole run, no warm-up)" % what, r["received_per_s"], r["received_gbytes_per_s"] * G,
                                      "%s / %s" % (cores(r["send_busy_cores"]), cores(r["recv_busy_cores"])), model4, note))
    r2 = take.get("rung2", {}).get(s)
    if r2:
        for name, label, above in (("udp_mmsg", "udp_mmsg before its tuning, batch 32, verified payload", "1a1"), ("udp_raw", "udp_mmsg --batch 1 (the suite's udp_raw)", "1a1"),
                                   ("tcp_framed", "tcp_framed before its tuning (batch 1, 64 KiB reads), verified payload", "1b1")):
            r = res(r2[name])
            add("2" + name, Row("2", label, r["rate_received"], r["gbytes_received"] * G, "%s / %s" % (cores(r["send_busy_cores"]), cores(r["recv_busy_cores"])), model4), above)
    for case in doc["cases"]:
        if case["group"] != "library4k" or not case["runs"] or case["runs"][0]["size"] != size:
            continue
        level, run = Level(case), case["runs"][0]
        per = 2 if run["pattern"] == "reqresp" else 1
        traffic = mb.CONSUME_ONLY_TRAFFIC if "--consume-only" in run["command"] else mb.TRAFFIC_PER_PAYLOAD_BYTE
        busy = level.rate / 1e9
        add("3" + case["key"], Row("3", "MDP, %s (%d CPUs for both processes)" % (level.label + verdict(level), len(run["cpus"].split(","))), level.rate, level.rate * per * size,
                                   "%s / %s" % (cores(level.send * busy), cores(level.recv * busy)), mb.rate(size, traffic) / per), "2udp_mmsg")
    return rows


def size_section(take, doc, size, memory=None):
    rows = table_for(take, doc, size, memory)
    if not rows:
        return []
    out = ["## %d B" % size, "", "Model ceiling at %d B: **%s** datagrams/s (%.2f GB/s) at 4 bytes per payload byte; %s at 6." % (
        size, millions(mb.rate(size, mb.CONSUME_ONLY_TRAFFIC)), mb.rate(size, mb.CONSUME_ONLY_TRAFFIC) * size / 1e9, millions(mb.rate(size, mb.TRAFFIC_PER_PAYLOAD_BYTE))), "",
        "| Rung | What | Rate /s | GB/s | CPU (cores, sender / receiver) | Of the rung above | Of the model |", "| --- | --- | --- | --- | --- | --- | --- |"]
    by_key = {k: row for k, row, _ in rows}
    notes = []
    for key, row, above in rows:
        text = ""
        if above and above in by_key:
            per = 2 if key.startswith("3p-rr") else 1
            text = "%s of %s" % (ratio(row.rate * per, by_key[above].rate), "rung " + by_key[above].rung + (" (best)" if above.endswith("T") else ""))
            if per == 2:
                text += " (2 datagrams a request)"
        out.append(row.line(text))
        if row.note:
            notes.append("%s: %s" % (row.what.split(",")[0].split(" (")[0], row.note))
    out.append("")
    if notes:
        out += ["Notes: " + "; ".join(sorted(set(notes))) + ".", ""]
    return out


def scaling(take, levels):
    out = ["## How the rate of the raw programs scales with threads", "",
           "Received rate of `raw_mmsg` (datagrams a second), `raw_tcp` and `raw_sctp` (messages a second), 1 to 4 sender threads (rows) against 1 to 3 receiver threads (columns), each thread pinned to "
           "a core of its own; one window a cell. A sender thread of a loopback also runs the receive half of its datagrams in softirq on its own core. At 1024 B `raw_mmsg` here sends datagrams of "
           "1024 B (the ladder's chain, above, sends the library's 1044), and the cell of 1 + 1 of the streams is the chain's median.", ""]
    substitute = {("raw_tcp", 1024): "tcp", ("raw_sctp", 1024): "sctp"}
    for rung, key, field, name in RAW:
        for size in SIZES:
            c = take.get(key, {}).get(str(size))
            if not c:
                continue
            out += ["### %s, %d B" % (name, size), "", "| senders \\ receivers | 1 | 2 | 3 |", "| --- | --- | --- | --- |"]
            for s in (1, 2, 3, 4):
                cells = []
                for r in (1, 2, 3):
                    g = res(c["grid"]["%dx%d" % (s, r)])
                    lost, rate = "", g["rates"][field]
                    if name == "raw_mmsg":
                        sent = g["window"]["send_datagrams"]
                        lost = ", loss %.1f %%" % (100 * g["lost_in_window"] / sent) if sent else ""
                    if (s, r) == (1, 1) and (name, size) in substitute and get(levels, substitute[(name, size)]).rate:
                        rate = get(levels, substitute[(name, size)]).rate
                    cells.append("%s%s" % (millions(rate), lost))
                out.append("| %d | %s |" % (s, " | ".join(cells)))
            out.append("")
    c = take.get("rung1a", {}).get("1024")
    if c:
        one_sender = max(res(c["grid"]["1x%d" % r])["rates"]["recv_datagrams_per_s"] for r in (1, 2, 3))
        one_receiver = max(res(c["grid"]["%dx1" % s])["rates"]["recv_datagrams_per_s"] for s in (1, 2, 3, 4))
        g11 = res(c["grid"]["1x1"])
        out += ["### Does sending a million datagrams a second need more threads than receiving them?", "",
                "At 1 KiB, one sender thread puts **%s** datagrams a second into the receiver (its core %s busy, of which softirq %s: the receive half of the loopback), and one receiver "
                "thread, fed by up to four senders, takes **%s**. So on this host, over the loopback, **%s**." % (
                    millions(one_sender), cores(g11["cpu_busy"]["send"]["busy_cores"]), cores(g11["cpu_busy"]["send"]["softirq_cores"]), millions(one_receiver),
                    "one thread each side is about as much as the other: the receiver is not the thread that is short" if one_receiver >= 0.85 * one_sender and one_receiver <= 1.15 * one_sender
                    else ("a receiver thread takes more than a sender thread gives: sending is what needs the threads" if one_receiver > one_sender
                          else "a receiver thread takes less than a sender thread gives: receiving is what needs the threads")), ""]
    return out


def threshold_of(row, size):
    """The rate threshold of a self row of the audit (twice the largest spread of the pair ratios), in percent; None when the row was not taken."""
    f = BENCH / "results/ladder/audit" / ("%s.%d.json" % (row, size))
    if not f.exists():
        return None
    d = json.loads(f.read_text())
    return d["threshold_percent"][d["metrics"][0]]


def evidence(take):
    out = ["## iperf2 and iperf3 against the raw programs at the same settings (rung 1i)", "",
           "iperf2 (`iperf -c ... -l SIZE -P 1`, TCP with `-N`, UDP with `-u -b 100G`) and iperf3 (`iperf3 -c ... -l SIZE -P 1 -J`, TCP with `-N`, or `--sctp`), each with a server of its "
           "own on the first receiver core and the client on the first sender core; the commands are in the take. They are separate evidence: outside the chain of fractions and held to no "
           "verdict of the suite (wire rate, no fill, no check). Each does one `write` or `send` per message, so the comparable raw cell is the raw program with `--batch 1` (the better of its spinning and its blocking receiver, which is how iperf receives). If an iperf "
           "beat its raw program, the raw program would be suboptimal or wrong.", "",
           "| Size | iperf2 UDP /s | `raw_mmsg --batch 1` /s | iperf2 UDP over it | iperf2 TCP /s (median of 3) | iperf3 TCP /s (median of 3) | `raw_tcp --batch 1` /s | `raw_tcp --batch 1 --rcvlowat 64KiB` /s | iperf2 over the better | iperf3 over the better | "
           "iperf3 SCTP `-w 4M` /s | `raw_sctp --batch 1` /s | iperf3 over it | iperf3 SCTP defaults /s |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    beaten, beyond = [], []
    for size in SIZES:
        s = str(size)
        a, b, c, ip = (take.get(k, {}).get(s) for k in ("rung1a", "rung1b", "rung1s", "rung1i"))
        if not (a and b and c and ip) or any("spin_batch1" not in x or "wait_batch1" not in x for x in (a, b, c)):
            continue

        def best(cell, field):  # one send a message, the better of the two receive modes (iperf's receiver blocks)
            return max(res(cell[k])["rates"][field] for k in ("spin_batch1", "wait_batch1"))
        ra, rb, rc = best(a, "recv_datagrams_per_s"), best(b, "recv_messages_per_s"), best(c, "recv_messages_per_s")
        rl = res(b["wait_batch1_lowat"])["rates"]["recv_messages_per_s"] if "wait_batch1_lowat" in b else 0
        iu, it, i3t, i3s, i3d = (res(ip[k])["received_per_s"] if k in ip else 0 for k in ("udp", "tcp", "iperf3_tcp", "iperf3_sctp", "iperf3_sctp_default"))
        for what, iper, raw, self_row in (("iperf2 UDP", iu, ra, "self-mmsg-1x1"), ("iperf2 TCP", it, max(rb, rl), "self-tcp-b1w"), ("iperf3 TCP", i3t, max(rb, rl), "self-tcp-b1w"),
                                          ("iperf3 SCTP", i3s, rc, "self-sctpc-1x1")):
            if iper > raw:
                thr = threshold_of(self_row, size)
                gap = 100.0 * (iper / raw - 1)
                beaten.append("%s at %d B (%s over %s, +%.1f %%, the raw program's threshold %s)" % (what, size, millions(iper), millions(raw), gap,
                                                                                                   "%.1f %%: %s" % (thr, "within it" if gap <= thr else "BEYOND it") if thr else "unknown"))
                if thr is None or gap > thr:
                    beyond.append(what)
        out.append("| %d B | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (size, millions(iu), millions(ra), ratio(iu, ra), millions(it), millions(i3t), millions(rb), millions(rl),
                                                                                            ratio(it, max(rb, rl)), ratio(i3t, max(rb, rl)), millions(i3s), millions(rc), ratio(i3s, rc), millions(i3d)))
    out += ["", "The three runs of each TCP cell (received messages a second; a loopback TCP run of one write per message has two modes at 4 KiB):", ""]
    for size in SIZES:
        ip = take.get("rung1i", {}).get(str(size), {})
        runs = ["%s %s" % (k, " / ".join(millions(x) for x in ip[k].get("runs", []))) for k in ("tcp", "iperf3_tcp") if k in ip and "runs" in ip[k]]
        if runs:
            out.append("* %d B: iperf2 %s; iperf3 %s" % (size, runs[0].replace("tcp ", "TCP ", 1), runs[1].replace("iperf3_tcp ", "TCP ", 1) if len(runs) > 1 else "-"))
    if not beaten:
        verdict = "No iperf figure is above the figure of its raw program at the same settings."
    elif beyond:
        verdict = ("**An iperf above its raw program beyond the raw program's own noise** (%s): the raw program is suboptimal there and is to be fixed. All the cases: %s." % (", ".join(sorted(set(beyond))), "; ".join(beaten)))
    else:
        verdict = ("An iperf above its raw program at the same settings in %d cells, **each within the threshold of the raw program against itself** (twice the largest spread of six rounds, `results/ladder/audit/`), "
                   "so not told from noise: %s." % (len(beaten), "; ".join(beaten)))
    out += ["", verdict, ""]
    return out


# ------------------------------------------------------------------------------------------------------------------ the page

def host_section(take, doc):
    fp = doc["fingerprint"]
    runs = [r for c in doc["cases"] for r in c["runs"]]
    busy = sorted(r["busy_before"] for r in runs if r.get("busy_before") is not None)
    reasons = sorted({x for r in runs for x in r.get("reasons", [])} | {x for k in ("rung0", "rung1a", "rung1b", "rung1s", "rung1i", "rung2") for size in take.get(k, {}).values()
                      for v in size.values() if isinstance(v, dict) for x in v.get("reasons", [])})
    discarded = sum(len(r.get("discarded", [])) for r in runs)
    state = fp["state"]
    revs = doc.get("revisions", {})
    out = ["Host: %s; %s; `rmem_max` %s, `wmem_max` %s. At the start: mains power %s, platform profile %s, governor %s, load %s. The levels are built from `mdp` `%s`, `mdp-bench` `%s`." % (
        fp["cpu"], fp["kernel"], fp["rmem_max"], fp["wmem_max"], "online" if state["ac_online"] else "OFFLINE", state["platform_profile"],
        ", ".join("%s x%d" % kv for kv in sorted(state["governor"].items())), state.get("load"), revs.get("mdp", "?")[:8], revs.get("bench", "?")[:8]), ""]
    if busy:
        out += ["The host is a desktop with its session running. Just before a cell of the levels, the share of the ladder's CPUs that something else kept busy was %s at the median and %s at "
                "the most; %d cells of the levels were discarded for mains power. %s" % (
                    pct(busy[len(busy) // 2]), pct(busy[-1]), discarded,
                    "Reasons the numbers stay orientation only: %s." % "; ".join(reasons) if reasons else "No reason to call the host state not confirmed was recorded."), ""]
    failed = [(c["key"], f["round"], f["why"]) for c in doc["cases"] for f in c.get("failed", [])]
    if failed:
        out += ["**Runs that failed** (their rows are of the rounds that did not):", ""] + ["* `%s`, round %d: %s" % (k, n, " ".join(w.split())[:200]) for k, n, w in failed] + [""]
    return out


def render(take, doc, memory=None):
    levels = levels_of(doc)
    out = ["# The ladder: what a message costs, from a copy in memory to the library", "",
           "Version 0.0.1 ([the index](README.md) says which build). **Orientation only**: one laptop, the loopback. Generated by `tools/results/ladder_page.py` from the committed takes (every run with its "
           "command and the host state: [`levels.json`](../ladder/levels.json), [`ladder.json`](../ladder/ladder.json)), which `tools/bench/ladder.py take` takes; `--check` holds the page. "
           "The programs: [raw-programs.md](../../docs/raw-programs.md). The levels, the totals of many connections, the profile, the examples and the competitors are of the build of this version; "
           "the memory and the tables of the raw rungs (the end of the page) were taken with earlier commits of programs that do not link the library (`memory.json` and `ladder.json` record them), "
           "the baselines in them before their tuning.", "",
           "**Conditions of the levels** (one set, so that two rows can be compared): messages of 1 KiB; one sender, one receiver over the loopback; %g s window after %g s warm-up; %d rounds "
           "of the whole list, one after the other; the figure is the median with the least and the most. Raw programs: sender on CPU 2, receiver on 4. `raw_mdp`: its protocol threads on 2 "
           "and 4, its application threads on 6 and 8. The library: both processes on CPUs 2,4,6,8, with %d messages open, at its defaults unless the row says otherwise." % (
               doc["seconds"], doc["warmup"], doc["rounds"], doc["window"]), ""]
    out += host_section(take, doc)
    out += summary(levels)
    out += account(levels)
    if memory:
        out += ["", "**Row 1 is the rate of one core**, not of the memory: what the memory gives a copy of 1 KiB, by one thread and by all of them, and what limits the one thread, is in "
                "[the memory at 1 KiB and above](#the-memory-at-1-kib-and-above), which also reads the 6 M line against it.", ""]
        out += memory_page.section(memory, get(levels, "mem"))
    out += profile_section(levels)
    out += [""]
    out += api_section(doc, levels)
    out += large_section(doc, memory)
    for names, title, base, text in GROUPS:
        out += group_section(doc, levels, names, title, base, text)
    out += loss_section(doc, levels)
    out += repair_section(doc, levels)
    for names, title, base, text in LIBRARY_GROUPS:
        out += group_section(doc, levels, names, title, base, text)
    out += pairs_section()
    out += examples_section(examples_doc())
    out += competitors_page.section(competitors_doc())
    out += raw_section(doc, levels)
    out += size_section(take, doc, 64, memory)
    out += size_section(take, doc, 4096, memory)
    out += scaling(take, levels)
    out += evidence(take)
    return "\n".join(out).rstrip() + "\n"


def check_functions(doc, functions=None):
    """The functions of the interface without a row, and the rows of functions it does not have."""
    functions, measured = set(declared() if functions is None else functions), measured_functions(doc)
    return sorted(functions - measured), sorted(measured - functions)


def main(argv):
    take, doc = json.loads(TAKE.read_text()), json.loads(LEVELS.read_text())
    wrong = check_large(doc)
    if wrong:
        print("ladder_page: copies of the large messages that are not the ones of their calls: %s" % "; ".join(wrong), file=sys.stderr)
        return 1
    missing, unknown = check_functions(doc)
    if missing or unknown:
        print("ladder_page: member functions of the interface of the take with no row: %s; rows of functions it does not have: %s"
              % (", ".join(missing) or "none", ", ".join(unknown) or "none"), file=sys.stderr)
        return 1
    problems = check_examples(examples_doc()) + competitors_page.problems(competitors_doc())
    if problems:
        print("ladder_page: the examples and the competitors: %s" % "; ".join(problems), file=sys.stderr)
        return 1
    memory = json.loads(MEMORY.read_text()) if MEMORY.exists() else None
    if memory:
        unsupported = memory_page.failed_claims(memory)
        if unsupported:
            print("ladder_page: the memory take no longer says: %s" % "; ".join(unsupported), file=sys.stderr)
            return 1
    text = render(take, doc, memory)
    if "--print" in argv:
        sys.stdout.write(text)
        return 0
    if "--check" in argv:
        if not PAGE.exists() or PAGE.read_text() != text:
            print("%s is not what tools/results/ladder_page.py gives from the committed takes; run it without --check" % PAGE, file=sys.stderr)
            return 1
        print("ladder_page: ok")
        return 0
    PAGE.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
