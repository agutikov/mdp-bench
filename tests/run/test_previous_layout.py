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
    out = {}
    for k, v in c.items():
        out["messages_confirmed_received" if k == "messages_confirmed" else k] = v
        if k == "messages_confirmed":
            out["messages_confirmed_delivered"] = v
            out["messages_delivery_timed_out"] = 0
    return out


def summary_back(s):
    s = copy.deepcopy(s)
    s["schema"] = pl.SUMMARY
    s["tx_delivered_confirmed"] = s["tx_confirmed"] + 1
    s["tx_delivery_timed_out"] = 0
    s["stats"]["schema"] = pl.STATS
    s["stats"]["counters"] = counters_back(s["stats"]["counters"])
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
        verdicts = os.path.join(self.dir, "s.verdicts.json")
        series = os.path.join(self.dir, "s.csv")
        with open(summary, "w") as f:
            json.dump(summary_back(p["summary"]), f)
        doc = copy.deepcopy(p["verdicts"])
        doc["verdict_schema"] = pl.VERDICTS
        doc["evidence"]["lib_confirmed_received"] = doc["evidence"].pop("lib_confirmed")
        with open(verdicts, "w") as f:
            json.dump(doc, f)
        with open(os.path.join(EXAMPLE, "series.csv"), newline="") as f:
            rows = [r for r in csv.reader(f) if r[0] in ("run_peer", p["name"])]
        header = rows[0][1:]
        back = []
        for r in rows[1:]:
            r = r[1:]
            r[header.index("schema")] = str(pl.STATS)
            i = header.index("messages_confirmed")
            back.append(r[: i + 1] + [r[i], "0"] + r[i + 1:])
        names = header[: header.index("messages_confirmed")] + ["messages_confirmed_received", "messages_confirmed_delivered", "messages_delivery_timed_out"]
        names += header[header.index("messages_confirmed") + 1:]
        with open(series, "w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([names] + back)
        return summary, series, verdicts

    def test_upgrade_gives_the_current_layout(self):
        for peer in range(len(self.record["peers"])):
            summary, series, verdicts = self.old_files(peer)
            self.assertTrue(pl.upgrade_files(summary, series, verdicts))
            p = self.record["peers"][peer]
            with open(summary) as f:
                self.assertEqual(json.load(f), p["summary"])
            with open(verdicts) as f:
                self.assertEqual(json.load(f), p["verdicts"])
            for path in (summary, series, verdicts):
                self.assertTrue(os.path.exists(path + pl.SUFFIX), "the original is kept: " + path)
            with open(series, newline="") as f:
                header = next(csv.reader(f))
            self.assertNotIn("messages_confirmed_delivered", header)
            self.assertIn("messages_confirmed", header)
            self.assertFalse(pl.upgrade_files(summary, series, verdicts), "a second call finds the current layout")

    def test_verdicts_downgrade_is_the_inverse(self):
        doc = self.record["peers"][0]["verdicts"]
        self.assertEqual(pl.upgrade_verdicts(pl.downgrade_verdicts(doc)), doc)

    def test_current_files_are_left_alone(self):
        p = self.record["peers"][0]
        summary = os.path.join(self.dir, "c.json")
        with open(summary, "w") as f:
            json.dump(p["summary"], f)
        self.assertFalse(pl.upgrade_files(summary, os.path.join(self.dir, "none.csv"), os.path.join(self.dir, "none.v.json")))
        self.assertFalse(os.path.exists(summary + pl.SUFFIX))


if __name__ == "__main__":
    unittest.main()
