#!/usr/bin/env python3
"""tools/previous_layout.py: the files of a build one layout back are upgraded to this tree's layout. The committed example of a
run is written back to the old layout (the inverse of what the tool does, in this test), upgraded, and must come out as it
was; the upgraded files validate against the generated schemas; a file already of the current layout is left alone."""
import copy
import csv
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import previous_layout as pl  # noqa: E402

EXAMPLE = os.path.join(ROOT, "tools", "collect", "example")


def counters_back(c):
    return {k: v for k, v in c.items() if k not in pl.ADDED}


def summary_back(s):
    s = copy.deepcopy(s)
    s["stats"]["schema"] = pl.STATS
    s["stats"]["counters"] = counters_back(s["stats"]["counters"])
    s["stats"].pop("memory")
    for p in s["stats"]["peers"]:
        p["counters"] = counters_back(p["counters"])
    return s


class Upgrade(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(EXAMPLE, "run.json")) as f:
            self.record = json.load(f)
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)

    def old_files(self, peer):
        p = self.record["peers"][peer]
        summary = os.path.join(self.dir, "s.json")
        series = os.path.join(self.dir, "s.csv")
        with open(summary, "w") as f:
            json.dump(summary_back(p["summary"]), f)
        with open(os.path.join(EXAMPLE, "series.csv"), newline="") as f:
            rows = [r for r in csv.reader(f) if r[0] in ("run_peer", p["name"])]
        header = rows[0][1:]
        i = header.index(pl.ADDED[0])
        n = len(pl.ADDED)
        back = []
        for r in rows[1:]:
            r = r[1:]
            r[header.index("schema")] = str(pl.STATS)
            back.append(r[:i] + r[i + n:])
        with open(series, "w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([header[:i] + header[i + n:]] + back)
        return summary, series, header

    def test_upgrade_gives_the_current_layout(self):
        for peer in range(len(self.record["peers"])):
            summary, series, current = self.old_files(peer)
            self.assertTrue(pl.upgrade_files(summary, series))
            want = copy.deepcopy(self.record["peers"][peer]["summary"])
            for name in pl.ADDED:
                want["stats"]["counters"][name] = 0
            for p in want["stats"]["peers"]:
                for name in pl.ADDED:
                    p["counters"][name] = 0
            want["stats"]["memory"] = {name: 0 for name in want["stats"]["memory"]}
            with open(summary) as f:
                self.assertEqual(json.load(f), want)
            for path in (summary, series):
                self.assertTrue(os.path.exists(path + pl.SUFFIX), "the original is kept: " + path)
            with open(series, newline="") as f:
                self.assertEqual(next(csv.reader(f)), current, "the columns of this layout, in their order")
            self.assertFalse(pl.upgrade_files(summary, series), "a second call finds the current layout")

    def test_the_memory_section_names_what_the_schema_names(self):
        import mdp_tree
        with open(mdp_tree.require_source("docs", "stats-schema.json")) as f:
            schema = json.load(f)
        self.assertEqual(list(pl.MEMORY), list(schema["$defs"]["memory"]["properties"]))
        self.assertEqual([c for c in schema["x-csv-columns"] if c in pl.ADDED], list(pl.ADDED))

    def test_current_files_are_left_alone(self):
        p = self.record["peers"][0]
        summary = os.path.join(self.dir, "c.json")
        with open(summary, "w") as f:
            json.dump(p["summary"], f)
        self.assertFalse(pl.upgrade_files(summary, os.path.join(self.dir, "none.csv")))
        self.assertFalse(os.path.exists(summary + pl.SUFFIX))


if __name__ == "__main__":
    unittest.main()
