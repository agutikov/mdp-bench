"""The suite's data directory: its layout, the state file (suite.json) and what `check` needs to see of it.

    <DATA>/suite.json   state: written after every item (to a temporary file, flushed, then renamed over the old one)
    <DATA>/manifest.toml, preflight.json, preflight.txt
    <DATA>/settle-noise.json   the noise bound the points of the directory are stopped by: a copy of the committed file, made when the directory is started
    <DATA>/env/ validate/ runs/ noise/ drift/ profiles/ probes/ items/<id>/ aside/  

No clock is read to decide anything: the readings written here (`started`, `ended`) are records.
"""
import hashlib
import json
import os
import re
import shutil
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, BENCH)
from lib import noisebound as nz, settle, suite_manifest as sm  # noqa: E402

SCHEMA = 1
SUITE = "suite.json"
SETTLE_NOISE = "settle-noise.json"


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime())


def slug(text):
    return re.sub(r"[^A-Za-z0-9_.=+-]+", "_", str(text))


def dir_name(label, commit, dirty, smoke, n, scale="full", jobs=1):
    kind = "-smoke" if smoke else "-quick" if scale == "quick" else ("-dirty" if dirty else "")
    return "suite-%s-%s%s%s-%d" % (slug(label), commit[:12], kind, "-par%d" % jobs if jobs > 1 else "", n)


def next_dir(root, label, commit, dirty, smoke, scale="full", jobs=1):
    """The path of the next free `<root>/suite-<label>-<commit12>[-dirty|-smoke|-quick][-par<jobs>]-<n>`."""
    n = 1
    while os.path.exists(os.path.join(root, dir_name(label, commit, dirty, smoke, n, scale, jobs))):
        n += 1
    return os.path.join(root, dir_name(label, commit, dirty, smoke, n, scale, jobs))


class NotAData(Exception):
    pass


class Data:
    def __init__(self, path):
        self.path = os.path.abspath(path)
        self.doc = None
        self.lock = threading.RLock()  # items taken at the same time record into one state file: every change of the document and its writing happen under it

    def p(self, *parts):
        return os.path.join(self.path, *parts)

    def exists(self):
        return os.path.isfile(self.p(SUITE))

    def load(self):
        try:
            with open(self.p(SUITE)) as f:
                self.doc = json.load(f)
        except (OSError, ValueError) as e:
            raise NotAData("%s: no readable %s (%s)" % (self.path, SUITE, e))
        if self.doc.get("schema") != SCHEMA:
            raise NotAData("%s: %s has schema %r, %d expected" % (self.path, SUITE, self.doc.get("schema"), SCHEMA))
        return self.doc

    def save(self):
        with self.lock:
            os.makedirs(self.path, exist_ok=True)
            tmp = self.p(SUITE + ".tmp")
            with open(tmp, "w") as f:
                json.dump(self.doc, f, indent=1)
                f.write("\n")
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, self.p(SUITE))

    def new(self, manifest_hash, profile, variants, label, label_name, build, preflight, runner_args, tools, include_skipped, scale="full", jobs=1, jobs_requested=1, lanes=None, lane_cores=0, switches=(), settle_entry=None):
        self.doc = {"schema": SCHEMA, "manifest_hash": manifest_hash, "profile": profile, "scale": scale, "jobs": jobs, "jobs_requested": jobs_requested, "lanes": lanes or [], "lane_cores": lane_cores,
                    "variants": variants, "label": label, "build_label": label_name, "switches": sorted(switches),
                    "build": build, "preflight": preflight, "runner_args": runner_args, "tools": tools, "include_skipped": include_skipped,
                    "started": now(), "finished": None, "items": {}, "auto_items": None}
        if settle_entry:
            self.doc["settle"] = settle_entry
        self.save()

    def record(self, ident, **fields):
        with self.lock:
            st = self.doc["items"].setdefault(ident, {})
            st.update(fields)
            self.save()
            return st

    def item_dir(self, ident):
        d = self.p("items", ident)
        os.makedirs(d, exist_ok=True)
        return d


def effective_manifest(m, auto_items):
    """The manifest with the jobs the profile selection added (suite.json `auto_items`) before the drift guard's end: what `check` holds the
    state against. A copy; the committed manifest is not touched."""
    if not auto_items:
        return m
    import copy
    e = copy.copy(m)
    items = list(m.items)
    at = next((n for n, i in enumerate(items) if i["id"] == "drift-end"), len(items))
    e.items = items[:at] + list(auto_items) + items[at:]
    return e


# ------------------------------------------------------------------------------------------------------ points that stop repeating

def start_settle(m, data_path, root=sm.ROOT):
    """Copies the manifest's noise file into a new directory; the `settle` entry of its suite.json."""
    with open(os.path.join(root, m.settle["noise"]), "rb") as f:
        text = f.read()
    os.makedirs(data_path, exist_ok=True)
    with open(os.path.join(data_path, SETTLE_NOISE), "wb") as f:
        f.write(text)
    return {"noise": SETTLE_NOISE, "sha256": hashlib.sha256(text).hexdigest(), "min_repeats": m.settle["min_repeats"]}


def settle_rule(doc, data_path):
    """The rule of a directory (settle.Rule), None for a directory whose points take every repeat; NotAData when the copy of the bound is not the one the state names."""
    s = doc.get("settle")
    if not s:
        return None
    path = os.path.join(data_path, s["noise"])
    try:
        with open(path, "rb") as f:
            same = hashlib.sha256(f.read()).hexdigest() == s["sha256"]
        if not same:
            raise NotAData("%s: %s is not the noise bound the state file names (sha256)" % (data_path, s["noise"]))
        return settle.Rule.load(path, s["min_repeats"])
    except (OSError, nz.NoiseError, ValueError) as e:
        raise NotAData("%s: the noise bound the points are stopped by cannot be read: %s" % (data_path, e))


def planned_runs(item, entry, variants=None):
    """The planned runs of a `runs` entry of an item of a full pass, of the variants asked for."""
    got = sm.selected_runs(entry) or []
    return [r for r in got if not variants or r["variant"] in variants]


def item_points(rule, item, entry, data_path, variants=None):
    """settle.Points of one `runs` entry: per point what was taken, what was not, and whether the rule accounts for it."""
    return settle.Points(rule, planned_runs(item, entry, variants), os.path.join(data_path, entry.get("dir", "runs")))


def settled_points(m, doc, data_path):
    """{item id: [point row of settle.Points]} of the entries of the items that ran whose points may stop; {} for a directory without the rule."""
    rule = settle_rule(doc, data_path)
    out = {}
    if rule is None:
        return out
    for i in m.items:
        if (doc.get("items", {}).get(i["id"]) or {}).get("outcome") != sm.RAN:
            continue
        for e in i.get("runs", []):
            if sm.settles(i, e):
                pts = item_points(rule, i, e, data_path, doc.get("variants"))
                out.setdefault(i["id"], []).append(pts)
    return out


def repeat_problems(m, doc, data_path):
    """The `REPEATS` problems of a directory: a planned repeat of an item that ran which is not there, without the runs before it settling the point."""
    try:
        by_item = settled_points(m, doc, data_path)
    except NotAData as e:
        return ["REPEATS %s" % e]
    return ["REPEATS %s: %s" % (ident, text) for ident, entries in by_item.items() for pts in entries for text in pts.problems()]


# --------------------------------------------------------------------------------------------------------------- files of an item

def item_paths(item, data_path, rids=None, scale="full"):
    """[(path relative to DATA, absolute path)] that must exist once an item `ran`: what it leaves (the design's layout)."""
    kind = item["kind"]
    rel = []
    if kind == "env":
        rel = ["env/%s.txt" % c["name"] for c in item["capture"]]
    elif kind == "validate":
        rel = ["validate/%s.txt" % item["check"]]
    elif kind in ("sweep", "drift"):
        rel = ["%s/%s/" % (r.get("dir", "runs"), r["sweep"]) for r in item["runs"]]
    elif kind == "probe":
        rel = [item["out"]]
    elif kind == "profile":
        name = item.get("name", item["job"])
        rel = ["profiles/%s%s" % (name, "" if t == 1 else ".r%d" % t) for t in range(1, (1 if scale == "quick" else item["takes"]) + 1)]
    return [(r, os.path.join(data_path, r)) for r in rel]


def files_for_check(m, doc, data_path):
    """{item id: [(relative path, exists)]} of the items that ran, for `suite_manifest.check_state`."""
    out = {}
    for i in m.items:
        st = doc.get("items", {}).get(i["id"])
        if st and st.get("outcome") == sm.RAN:
            out[i["id"]] = [(rel, os.path.exists(path)) for rel, path in item_paths(i, data_path, scale=doc.get("scale", "full"))]
    return out


def move_aside(data_path, src, sweep, name):
    """Moves a folder (a run, an item's data) to aside/<sweep>/<name>; the path it went to."""
    dest = os.path.join(data_path, "aside", sweep, name)
    n = 1
    while os.path.exists(dest):
        n += 1
        dest = os.path.join(data_path, "aside", sweep, "%s.%d" % (name, n))
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    shutil.move(src, dest)
    return dest
