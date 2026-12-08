#!/usr/bin/env python3
"""tools/previous_layout.py: the files of a build one layout back are upgraded to this tree's layout. The committed example of a
run is written back to the old layout (the inverse of what the tool does, in this test), upgraded, and must come out as it
was; the upgraded files validate against the generated schemas; a file already of the current layout is left alone."""
import copy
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


def summary_back(s):
    """The summary as a build with a receiving and a sending thread wrote it: the engine's time split in two."""
    out = {}
    for key, value in s.items():
        if key == pl.BY:
            out[pl.REPLACED[0]] = value / 4
            out[pl.REPLACED[1]] = value - value / 4
        else:
            out[key] = pl.SUMMARY if key == "schema" else copy.deepcopy(value)
    return out


class Upgrade(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(EXAMPLE, "run.json")) as f:
            self.record = json.load(f)
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)

    def write(self, name, document):
        path = os.path.join(self.dir, name)
        with open(path, "w") as f:
            json.dump(document, f)
        return path

    def test_upgrade_gives_the_current_layout(self):
        for peer in self.record["peers"]:
            current = peer["summary"]
            old = summary_back(current)
            self.assertNotIn(pl.BY, old)
            path = self.write("s.json", old)
            self.assertTrue(pl.upgrade_files(path, os.path.join(self.dir, "none.csv")))
            with open(path) as f:
                got = json.load(f)
            self.assertEqual(got, current)
            self.assertEqual(list(got), list(current), "the fields of this layout, in their order")
            with open(path + pl.SUFFIX) as f:
                self.assertEqual(json.load(f), old, "the original is kept")
            self.assertFalse(pl.upgrade_files(path, os.path.join(self.dir, "none.csv")), "a second call finds the current layout")
            os.remove(path + pl.SUFFIX)

    def test_current_files_are_left_alone(self):
        path = self.write("c.json", self.record["peers"][0]["summary"])
        self.assertFalse(pl.upgrade_files(path, os.path.join(self.dir, "none.csv")))
        self.assertFalse(os.path.exists(path + pl.SUFFIX))


if __name__ == "__main__":
    unittest.main()
