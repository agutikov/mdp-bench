#!/usr/bin/env python3
"""run_mutations.py MDP_PEER: the verdicts catch what they are meant to catch.

MDP_PEER is mdp_peer of a build made with -Dmutations=true. Each mutation (a switch in the library or in the peer,
selected by the environment variable MDP_MUTATION) breaks one thing; a sender and a receiver run on loopback with it on
at one end, and the verdict documents of both are judged by tools/verify_run.py. The mutation must be caught by the
verdict meant for it, and only by verdicts that plausibly follow from it (the table says which); the run is
ineligible for goodput claims; the peer with the defect exits 1 and the other one 0. The same scenario without the
mutation must pass every verdict (an unmutated run in the mutation build is a control, not an assumption).

  skip_dedup          at the receiver  a message that was received before is delivered again       unique_delivery
  corrupt_after_crc   at the sender    a byte of every 7th message changed after its checksum,    integrity at the receiver (a gap follows:
                                       before it is sent                                          unique_delivery)
  leak_buffer         at the receiver  a buffer the size of the message is never freed            bounded_memory
  stall_drain         at the sender    the confirmation of every 100th message never reaches the  eventual_completion, loss_accounting
                                       application
  swap_blocks         at the receiver  take() lists the first two blocks of a message of several      integrity (a gap follows: unique_delivery)
                                       blocks in each other's place
  early_give_back     at the receiver  take() gives the blocks of a message of several blocks back    integrity (a gap follows: unique_delivery;
                                       to the pool as it hands the view out                       a stream that does not end: eventual_completion)

(copy_on_commit, commit_message() copying the blocks once more, is caught by the copy test of the library: mdp/tests/mutation_copies.py.)

swap_blocks and early_give_back run with both peers on the batch calls and messages of 8 and 16 blocks.

skip_dedup and stall_drain also run with the traffic on the batch calls (--api batch at both ends), where the outcomes
come from batch_sender::completed(); skip_dedup once more in consume-only, where the receiver reads the number of a
message and nothing else (integrity is unavailable there, in the control too).

No timing is asserted: a run ends when its messages are counted, and the verdicts are functions of counts and progress.
"""
import json
import os
import re
import socket
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import verify_run  # noqa: E402

PEER = sys.argv[1]
LOCAL = "127.0.0.1"
COMMON = ["--log-level", "warn", "--stats-interval", "50ms", "--linger", "150ms", "--drain-timeout", "30s"]
FAST = "packet_retransmission_timeout=20ms,peer_heartbeat_delay=10ms,retransmission_retry_limit=60"
WORK = tempfile.mkdtemp(prefix="mdp_mutation_")
failures = []
counter = [0]


def check(cond, what):
    if not cond:
        failures.append(what)
        print("  FAILED: " + what)


class Peer:
    def __init__(self, name, args, mutation=None):
        counter[0] += 1
        base = os.path.join(WORK, "%02d_%s" % (counter[0], name))
        self.json, self.verdicts = base + ".json", base + ".verdicts.json"
        env = dict(os.environ)
        env.pop("MDP_MUTATION", None)
        if mutation:
            env["MDP_MUTATION"] = mutation
        cmd = [PEER, "--listen", LOCAL + ":0", "--json", self.json, "--verdicts", self.verdicts, "--config", FAST] + COMMON + args
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
        line = self.p.stdout.readline()
        while line.startswith("[") and "listening on" not in line:
            line = self.p.stdout.readline()
        m = re.search(r"listening on (\S+):(\d+)", line)
        self.port = int(m.group(2)) if m else None
        self.out = line

    def dest(self):
        return "%s:%d" % (LOCAL, self.port)

    def wait(self):
        out, _ = self.p.communicate(timeout=300)
        self.out += out
        return self.p.returncode


def run_pair(name, sender_args, mutation=None, target=None, receiver_args=()):
    """A receiver and a sender; `mutation` is on at `target` (sender or receiver). Returns the exit codes and the verify_run report."""
    rx = Peer(name + "_rx", ["--expect-sources", "1", "--duration", "60s"] + list(receiver_args),
              mutation if target == "receiver" else None)
    tx = Peer(name + "_tx", ["--dest", rx.dest()] + sender_args, mutation if target == "sender" else None)
    codes = {"sender": tx.wait(), "receiver": rx.wait()}
    report, ok = verify_run.check_run([tx.verdicts, rx.verdicts], PEER, [tx.json, rx.json])
    docs = {"sender": json.load(open(tx.verdicts)), "receiver": json.load(open(rx.verdicts))}
    return codes, report, ok, docs


# mutation: (the peer it is on at, the peer whose verdicts catch it, sender arguments, verdicts that must fail there,
#            verdicts that may fail there, the verdict that must be a pass in the control)
MUTATIONS = {
    "skip_dedup": ("receiver", "receiver", ["--count", "3000", "--size", "512", "--outstanding", "64", "--dup-rate", "0.2"],
                   {"unique_delivery"}, {"unique_delivery"}, None),
    "corrupt_after_crc": ("sender", "receiver", ["--count", "3000", "--size", "4KiB", "--outstanding", "64"],
                          {"integrity"}, {"integrity", "unique_delivery"}, None),
    "leak_buffer": ("receiver", "receiver", ["--count", "40000", "--size", "4KiB", "--outstanding", "64"],
                    {"bounded_memory"}, {"bounded_memory"}, "bounded_memory"),
    "stall_drain": ("sender", "sender", ["--count", "1000", "--size", "512", "--outstanding", "64", "--drain-timeout", "2s"],
                    {"eventual_completion", "loss_accounting"}, {"eventual_completion", "loss_accounting"}, None),
}

BATCH = ["--api", "batch"]
BLOCKS = {
    "swap_blocks": ("receiver", "receiver", ["--count", "1500", "--size", "8KiB", "--outstanding", "32"],
                    {"integrity"}, {"integrity", "unique_delivery"}, None),
    "early_give_back": ("receiver", "receiver", ["--count", "3000", "--size", "16KiB", "--outstanding", "64"],
                        {"integrity"}, {"integrity", "unique_delivery", "eventual_completion"}, None),
}
UNREAD = BATCH + ["--consume-only"]
SKIP_DEDUP, STALL_DRAIN = MUTATIONS["skip_dedup"], MUTATIONS["stall_drain"]
# (the mutation, what the case is called, the arguments of both peers added to the receiver's and the sender's, the row)
CASES = [(name, name, [], row) for name, row in MUTATIONS.items()] + [(name, name, BATCH, row) for name, row in BLOCKS.items()] + [
    ("skip_dedup", "skip_dedup_batch", BATCH, SKIP_DEDUP),
    ("skip_dedup", "skip_dedup_batch_unread", UNREAD, SKIP_DEDUP),
    ("stall_drain", "stall_drain_batch", BATCH, STALL_DRAIN),
]

for mutation, case, both, (target, caught_at, args, must, may, control_verdict) in CASES:
    print("== %s (on at the %s, caught at the %s)" % (case, target, caught_at))
    other = "receiver" if caught_at == "sender" else "sender"
    args = args + both
    judged = both != UNREAD  # consume-only checks no payload: the run is claimed by nobody
    # control: the same scenario, the same build, the mutation not selected
    codes, report, ok, docs = run_pair(case + "_control", args, receiver_args=both)
    check(ok, "%s control: the documents disagree with the rules or the summaries: %s" % (case, report["errors"]))
    check(codes == {"sender": 0, "receiver": 0}, "%s control: exit statuses %s" % (case, codes))
    if judged:
        check(report["eligible"], "%s control: not eligible: %s" % (case, report["verdicts"]))
    else:
        got = docs["receiver"]["verdicts"]
        check(got["unique_delivery"]["status"] == "pass" and got["integrity"]["status"] == "unavailable",
              "%s control: %s" % (case, got))
    for peer_name, d in docs.items():
        check(not d["failed"], "%s control: %s failed %s" % (case, peer_name, d["failed"]))
    if control_verdict:
        for peer_name, d in docs.items():
            check(d["verdicts"][control_verdict]["status"] == "pass", "%s control: %s %s is %s" % (
                case, peer_name, control_verdict, d["verdicts"][control_verdict]))
    # mutated
    codes, report, ok, docs = run_pair(case, args, mutation, target, both)
    failed = set(docs[caught_at]["failed"])
    print("   failed: %s   exit statuses: %s   run %s" % (sorted(failed), codes, "ELIGIBLE" if report["eligible"] else "ineligible"))
    check(ok, "%s: the documents disagree with the rules or the summaries: %s" % (case, report["errors"]))
    check(must <= failed, "%s: not caught by %s (failed: %s)" % (case, sorted(must - failed), sorted(failed)))
    check(failed <= may, "%s: failed %s, which does not plausibly follow (allowed: %s)" % (case, sorted(failed - may), sorted(may)))
    check(not report["eligible"], "%s: the run is still eligible for goodput claims" % case)
    check(codes[caught_at] == 1, "%s: exit status of the peer that catches it is %s" % (case, codes[caught_at]))
    check(not docs[other]["failed"] and codes[other] == 0, "%s: the other peer failed %s (exit %s)" % (case, docs[other]["failed"], codes[other]))

print("run_mutations: %d failures" % len(failures))
sys.exit(1 if failures else 0)
