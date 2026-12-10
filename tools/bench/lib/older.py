"""The run record of a build whose tree writes documents of another layout than this one.

A comparison across many revisions has peers whose summaries and verdicts the tools of this tree do not read
(tools/previous_layout.py reads the layout directly before the current one, nothing older). Every build folder of tools/builds.py
has the source tree it was built from, tools and schemas included: the record of such a run is built by the `run_record` of that
tree, in a process of its own, from the same files. Everything else of the run (the processes, the window, the collectors, the
bench section) is this tree's, so the runs of old and new builds in one take are measured alike.
"""
import json
import os
import subprocess
import sys

import previous_layout
import run_record

LAYOUTS = ("docs/verdict-schema.json", "docs/peer-summary-schema.json", "docs/run-schema.json")
HERE_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))

SCRIPT = """
import json, sys
sys.path.insert(0, sys.argv[1])
import run_record
given = json.load(sys.stdin)
try:
    record, series = run_record.build(given["peers"], given["fingerprint"], given["mdp_peer"])
except run_record.RunRecordError as e:
    json.dump({"error": str(e)}, sys.stdout)
else:
    json.dump({"record": record, "series": series}, sys.stdout)
"""


def versions(root):
    """The version of every layout of a source tree; None for one it does not have."""
    out = []
    for name in LAYOUTS:
        try:
            with open(os.path.join(root, name), encoding="utf8") as f:
                out.append(json.load(f).get("x-schema-version"))
        except (OSError, ValueError):
            out.append(None)
    return tuple(out)


def as_written(peer):
    """The peer entry with the files the process wrote, where this tree's runner has rewritten them to its own layout."""
    kept = dict(peer, previous_layout=False)
    for key in ("json", "csv"):
        if os.path.exists(peer[key] + previous_layout.SUFFIX):
            kept[key] = peer[key] + previous_layout.SUFFIX
    return kept


def use(runner, source, here=HERE_ROOT):
    """Sets a runner to build and validate its records with the tools of `source`, the tree of its side; does nothing when the
    layouts of that tree are this tree's. True when it did."""
    if source is None or versions(source) == versions(here):
        return False
    tools = os.path.join(source, "tools")

    def build(peers, fingerprint, mdp_peer):
        given = {"peers": [as_written(p) for p in peers], "fingerprint": fingerprint, "mdp_peer": mdp_peer}
        r = subprocess.run([sys.executable, "-c", SCRIPT, tools], input=json.dumps(given), capture_output=True, text=True)
        if r.returncode != 0:
            raise run_record.RunRecordError("the run_record of %s failed: %s" % (source, r.stderr[-2000:]))
        said = json.loads(r.stdout)
        if "error" in said:
            raise run_record.RunRecordError(said["error"])
        return said["record"], said["series"]

    runner.record_builder = build
    runner.record_schema = os.path.join(source, "docs", "run-schema.json")
    return True
