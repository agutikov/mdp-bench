"""The annotations of a report: words that interpret the data, kept next to the generated numbers and held to them.

Files: `<DIR>/<section>.toml` for the directory `--annotations DIR` names (default `tools/bench/annotations`; there may be none).
Each has `reference = "<commit>"` (the mdp build its notes were written for) and `[[note]]` entries:

    id            unique
    section       a section id of the manifest (the note is printed at the head of that section), or
    row           "sweep/variant/value": a row of `tables/<sweep>.csv` (printed under that sweep's table), with
      metric         `primary_median`, `<metric>_median` of the report's metrics (`rtt_p99_us_median`, `cpu_ns_per_unit_median`, ...), `spread` or `ratio`
                     (the median over the reference variant's), the column the words were written against
      written_against  its value then
      tolerance      "6%" (default: the noise bound of the row's class in the directory, else the sweep's spread limit); a wider one carries `reason`
    issue         the id of a known issue (tools/bench/issues.toml; printed at the head of the limitations section): it must be open
    text          the words, verbatim
    sweeps        optional: sweeps the words depend on (a section or issue note): shown and checked only when each ran in the directory
    issues        optional: known issues the words rely on (a section note): each must be open
    source        optional: where the words came from (informational)

`check` fails (`ANNOTATION`) on a stale note: its row is gone from a sweep that ran, its number moved past the tolerance, its issue is no longer open or is not
listed, its section is not one of the manifest's. A note whose sweeps did not run is neither shown nor checked (the not-run list says so). Notes are shown only
for a directory whose recorded `build.reference` is the file's `reference` with the library tree unchanged; another build gets its own notes or none.
The report prints a stale note, marked STALE, rather than dropping it.
"""
import os
import re
import sys
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.abspath(os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(BENCH, "..", ".."))
sys.path.insert(0, BENCH)
from lib import aggregate as ag, known_issues, render  # noqa: E402

ANNOTATIONS = os.path.join(BENCH, "annotations")
KEYS = ("section", "row", "issue")
ISSUE = known_issues.NAME
STALE, SHOWN, HIDDEN = "STALE", "shown", "not shown"


class NotesError(Exception):
    def __init__(self, errors):
        super().__init__("\n".join(errors))
        self.errors = errors


def load(directory=ANNOTATIONS):
    """({"reference": commit or None}, [note dict, with `file`]) of every .toml file of the directory, in file name order; NotesError on a malformed file."""
    notes, errors, refs = [], [], set()
    if not os.path.isdir(directory):
        return {"references": []}, []
    for name in sorted(os.listdir(directory)):
        if not name.endswith(".toml"):
            continue
        path = os.path.join(directory, name)
        try:
            with open(path, "rb") as f:
                raw = tomllib.load(f)
        except (OSError, tomllib.TOMLDecodeError) as e:
            errors.append("%s: %s" % (name, e))
            continue
        ref = raw.get("reference")
        if not isinstance(ref, str) or not re.fullmatch(r"[0-9a-f]{12,40}", ref):
            errors.append("%s: `reference` (the commit the notes were written for) is required" % name)
        else:
            refs.add(ref)
        for n in raw.get("note", []):
            n = dict(n, file=name)
            where = "%s: note %s" % (name, n.get("id", "?"))
            keys = [k for k in KEYS if k in n]
            if len(keys) != 1:
                errors.append("%s: exactly one of section, row, issue is required" % where)
            if not isinstance(n.get("id"), str) or not n.get("text"):
                errors.append("%s: id and text are required" % where)
            if "row" in n:
                if n["row"].count("/") < 2:
                    errors.append("%s: row is `sweep/variant/value`" % where)
                if "metric" not in n or not isinstance(n.get("written_against"), (int, float)):
                    errors.append("%s: a row note has `metric` and a numeric `written_against`" % where)
                if "tolerance" in n and (parse_tolerance(n["tolerance"]) is None):
                    errors.append("%s: tolerance is a percent such as \"6%%\"" % where)
                if "tolerance" in n and not n.get("reason"):
                    errors.append("%s: a tolerance wider than the default carries a `reason`" % where)
            if "issue" in n and not ISSUE.match(n["issue"]):
                errors.append("%s: issue is F-nnn" % where)
            for f in n.get("issues", []):
                if not ISSUE.match(f):
                    errors.append("%s: issues lists F-nnn ids" % where)
            notes.append(n)
    ids = [n.get("id") for n in notes]
    for i in sorted({x for x in ids if ids.count(x) > 1}):
        errors.append("note id %s is used twice" % i)
    if len(refs) > 1:
        errors.append("the files name more than one reference commit: %s" % ", ".join(sorted(refs)))
    if errors:
        raise NotesError(errors)
    return {"references": sorted(refs)}, notes


def parse_tolerance(text):
    m = re.fullmatch(r"\s*([0-9]+(?:\.[0-9]+)?)\s*%\s*", str(text))
    return float(m.group(1)) if m else None


# ------------------------------------------------------------------------------------------------------------------------ the facts

class Facts:
    """What the notes are held against: the sweeps of a data directory's `runs/`, read when a note names them."""

    def __init__(self, runs_dir, orientation, noise, section_ids, issues):
        self.runs_dir, self.orientation, self.noise, self.section_ids, self.issues = runs_dir, orientation, noise, set(section_ids), issues
        self._sweeps = {}

    def ran(self, sweep):
        d = os.path.join(self.runs_dir, sweep)
        if not os.path.isdir(d):
            return False
        return any(os.path.isfile(os.path.join(d, n, "status.json")) for n in os.listdir(d))

    def sweep(self, name):
        if name not in self._sweeps:
            runs = ag.read_sweep(self.runs_dir, name, self.orientation)
            self._sweeps[name] = render.Sweep(name, runs, self.orientation, None, None, self.noise) if runs else None
        return self._sweeps[name]

    def metric(self, sweep, variant, value, metric):
        """(number, why not): the value of a row's column, or (None, the reason it has none)."""
        sw = self.sweep(sweep)
        if sw is None or not sw.klass:
            return None, "the sweep has no readable run"
        point = next((p for p in sw.ordered if p["variant"] == variant and ag.value_text(sw.param, p["value"]) == value), None)
        if point is None:
            return None, "no point %s at %s" % (variant, value)
        if metric == "primary_median":
            metric = sw.primary() + "_median"
        if metric == "spread":
            st = point["stats"].get(sw.primary())
            s = ag.spread_of(st, "range_over_median")
            return (s, "no spread") if s is None else (s, "")
        if metric == "ratio":
            row = next((r for r in sw.compared if r["variant"] == variant and ag.value_text(sw.param, r["value"]) == value), None)
            return (row["ratio"], "") if row else (None, "no ratio: %s is the reference or the reference has no number there" % variant)
        if metric.endswith("_median"):
            st = point["stats"].get(metric[:-len("_median")])
            return (st["median"], "") if st else (None, "the point has no counted %s" % metric)
        return None, "unknown metric %s" % metric

    def tolerance(self, note, sweep):
        if "tolerance" in note:
            return parse_tolerance(note["tolerance"]), "given"
        sw = self.sweep(sweep)
        if sw is not None and sw.klass:
            return float(sw.bound), "the noise bound of class %s" % sw.klass if sw.noise is not None else "the sweep's spread limit"
        return 10.0, "the default"


def evaluate(notes, facts, scope_ok, scope_why=""):
    """[(note, status, text)]: STALE with the reason, shown, or not shown with the reason."""
    out = []
    for n in notes:
        if not scope_ok:
            out.append((n, HIDDEN, scope_why))
            continue
        sweeps = list(n.get("sweeps", []))
        if "row" in n:
            sweeps = [n["row"].split("/")[0]]
        missing = [s for s in sweeps if not facts.ran(s)]
        if missing:
            out.append((n, HIDDEN, "its sweep did not run in this directory: %s" % ", ".join(missing)))
            continue
        reason = None
        if "section" in n and n["section"] not in facts.section_ids:
            reason = "its section %s is not a section of the manifest" % n["section"]
        for f in ([n["issue"]] if "issue" in n else []) + list(n.get("issues", [])):
            is_open = facts.issues.get(f)
            if is_open is None:
                reason = reason or "issue %s is not a known issue" % f
            elif not is_open:
                reason = reason or "issue %s is no longer open" % f
        if "row" in n and reason is None:
            sweep, variant, value = n["row"].split("/", 2)
            now, why = facts.metric(sweep, variant, value, n["metric"])
            if now is None:
                reason = "row %s is gone (%s)" % (n["row"], why)
            else:
                tol, _what = facts.tolerance(n, sweep)
                was = n["written_against"]
                moved = abs(now / was - 1) * 100 if was else (0.0 if now == 0 else float("inf"))
                if moved > tol:
                    reason = "row %s: %s is %.6g now, %.6g when the words were written (%.1f %% apart, tolerance %.1f %%)" % (n["row"], n["metric"], now, was, moved, tol)
        out.append((n, STALE, reason) if reason else (n, SHOWN, ""))
    return out


def scope_of(doc, notes_meta):
    """(shown?, why not): notes are shown for a directory of the build they were written for."""
    refs = notes_meta.get("references", [])
    if doc.get("scale") == "quick":
        return False, "QUICK SCALE: the numbers of this directory are shortened runs, not the numbers the notes were written against"
    if doc.get("jobs", 1) > 1:
        return False, "PARALLEL x%d: the numbers of this directory were taken beside other items, not the numbers the notes were written against" % doc["jobs"]
    if not refs:
        return True, ""
    ref = (doc.get("build") or {}).get("reference")
    if not ref:
        return False, "this directory records no `--reference`: its build is not known to be the baseline build the notes were written for (%s)" % refs[0][:12]
    if not refs[0].startswith(ref["commit"][:12]) and not ref["commit"].startswith(refs[0][:12]):
        return False, "this directory's reference build is %s, the notes were written for %s" % (ref["commit"][:12], refs[0][:12])
    if not ref.get("library_tree_same"):
        return False, "the library tree of this directory differs from the reference build %s" % refs[0][:12]
    return True, ""


def problems(evaluated):
    return ["ANNOTATION %s: %s" % (n["id"], text) for n, status, text in evaluated if status == STALE]


# ------------------------------------------------------------------------------------------------------------------------ printing

def block(n, status, text, now=None):
    mark = "**STALE** (%s) " % text if status == STALE else ""
    body = "\n".join(("> " + l) if l.strip() else ">" for l in n["text"].strip().split("\n"))
    if "row" in n:
        head = "Note `%s` (row `%s`, %s %.6g when written)" % (n["id"], n["row"], n["metric"], n["written_against"])
    elif "issue" in n:
        head = "Note `%s` (issue %s)" % (n["id"], n["issue"])
    else:
        head = "Note `%s`" % n["id"]
    if n.get("source"):
        head += ", from `%s`" % n["source"]
    return "%s%s\n\n%s\n" % (mark, head + ":" if not mark else head + ":", body)


def notes_of(evaluated, **kw):
    """The shown (and stale) notes with the given key value, e.g. section="primary", in file order."""
    out = []
    for n, status, text in evaluated:
        if status == HIDDEN:
            continue
        if all(n.get(k) == v for k, v in kw.items()):
            out.append((n, status, text))
    return out


def notes_of_sweep(evaluated, sweep):
    return [(n, s, t) for n, s, t in evaluated if s != HIDDEN and "row" in n and n["row"].split("/")[0] == sweep]


def annotations_page(evaluated, scope_ok, scope_why, meta):
    lines = ["# Annotations", ""]
    lines.append("The curated reading of the numbers, kept beside the generated ones (the format and the rules of staleness: `tools/bench/lib/suite_report_notes.py`). "
                 "Reference build of the notes: %s." % (", ".join(r[:12] for r in meta.get("references", [])) or "none"))
    lines.append("")
    if not scope_ok:
        lines += ["No note is shown: %s." % scope_why, ""]
    counts = {SHOWN: 0, STALE: 0, HIDDEN: 0}
    for _n, s, _t in evaluated:
        counts[s] += 1
    lines += ["%d notes: %d shown, %d STALE, %d not shown." % (len(evaluated), counts[SHOWN], counts[STALE], counts[HIDDEN]), "",
              "| note | key | where it is printed | state |", "| --- | --- | --- | --- |"]
    for n, s, t in evaluated:
        key = n.get("row") or n.get("issue") or n.get("section")
        lines.append("| `%s` | %s | %s | %s |" % (n["id"], key, "section `%s`" % n["section"] if "section" in n else ("limitations" if "issue" in n else "the table of `%s`" % n["row"].split("/")[0]),
                                                  s if s == SHOWN else "%s: %s" % (s, t)))
    return "\n".join(lines) + "\n"
