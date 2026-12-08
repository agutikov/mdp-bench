#!/usr/bin/env python3
"""previous_layout.py: reads the output of a build that wrote the layout before the current one.

A build kept as the reference of a comparison (tools/builds.py) is older than this tree, and the documents its `mdp_peer`
writes (summary, verdicts, statistics, series) have the layout of its time. The run record is of the current layout, so the
runner upgrades the files of such a run in place right after the processes end, keeping each original beside it with the
suffix `.previous-layout`. Only the layout directly before the current one is known; an older one is refused by the schemas.

What changed from that layout to this one (one library thread):

  summary, schema 4 -> 5   `cpu_recv_thread_s` and `cpu_send_thread_s` are one field, `cpu_engine_thread_s`: of a build with the
                           two threads it is their sum, the CPU time of the library's threads
  statistics, verdicts,    unchanged
  series

  tools/previous_layout.py SUMMARY.json SERIES.csv VERDICTS.json    upgrade the files of one process (prints `upgraded` or `current`)
"""
import json
import os
import sys

SUFFIX = ".previous-layout"
SUMMARY = 4  # the summary layout before the current one
REPLACED = ("cpu_recv_thread_s", "cpu_send_thread_s")
BY = "cpu_engine_thread_s"


def upgrade_summary(summary):
    if summary.get("schema") != SUMMARY:
        return summary
    out = {}
    for key, value in summary.items():  # the new field takes the place of the first of the two
        if key == REPLACED[0]:
            out[BY] = sum(summary[k] for k in REPLACED)
        elif key != REPLACED[1]:
            out[key] = SUMMARY + 1 if key == "schema" else value
    return out


def downgrade_verdicts(doc):
    """The verdicts as the build of the previous layout reads them: this change of layout left them alone."""
    return doc


def is_previous(summary_path):
    with open(summary_path) as f:
        return json.load(f).get("schema") == SUMMARY


def upgrade_files(summary_path, series_path):
    """Upgrades the files of one process in place when they are of the previous layout; True when it did. This change of
    layout left the series (`series_path`) alone."""
    del series_path
    if not os.path.exists(summary_path) or not is_previous(summary_path):
        return False
    with open(summary_path) as f:
        summary = json.load(f)
    os.replace(summary_path, summary_path + SUFFIX)
    with open(summary_path, "w") as f:
        json.dump(upgrade_summary(summary), f, indent=1)
        f.write("\n")
    return True


def main(argv):
    if len(argv) != 4:
        sys.exit(__doc__)
    print("upgraded" if upgrade_files(*argv[1:3]) else "current")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
