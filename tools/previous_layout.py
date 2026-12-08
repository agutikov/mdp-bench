#!/usr/bin/env python3
"""previous_layout.py: reads the output of a build that wrote the layout before the current one.

A build kept as the reference of a comparison (tools/builds.py) is older than this tree, and the documents its `mdp_peer`
writes (summary, verdicts, statistics, series) have the layout of its time. The run record is of the current layout, so the
runner upgrades the files of such a run in place right after the processes end, keeping each original beside it with the
suffix `.previous-layout`. Only the layout directly before the current one is known; an older one is refused by the schemas.

What changed from that layout to this one (early retransmission):

  statistics, version 13 -> 14   the counter `tx_decided_early_retransmission_packets` is new (in the instance, in every peer, and as a column of the
                                 series); a build without it sent nothing before a timer, so it is 0
  summary, verdicts              unchanged

  tools/previous_layout.py SUMMARY.json SERIES.csv VERDICTS.json    upgrade the files of one process (prints `upgraded` or `current`)
"""
import csv
import json
import os
import sys

SUFFIX = ".previous-layout"
STATS = 13  # the statistics layout before the current one
ADDED = "tx_decided_early_retransmission_packets"
AFTER = "tx_decided_retransmission_bytes"  # the column the new one follows


def _counters(counters):
    return dict(counters, **{ADDED: 0})


def upgrade_stats(stats):
    stats = dict(stats, schema=STATS + 1, counters=_counters(stats["counters"]))
    stats["peers"] = [dict(p, counters=_counters(p["counters"])) for p in stats["peers"]]
    return stats


def upgrade_summary(summary):
    if summary.get("stats", {}).get("schema") != STATS:
        return summary
    return dict(summary, stats=upgrade_stats(summary["stats"]))


def upgrade_series(rows):
    """The rows of a series file (lists of text) of the previous layout, as of the current one."""
    header = rows[0]
    at = header.index(AFTER) + 1
    schema = header.index("schema")
    out = [header[:at] + [ADDED] + header[at:]]
    for r in rows[1:]:
        r = list(r)
        if r[schema] == str(STATS):
            r[schema] = str(STATS + 1)
        out.append(r[:at] + ["0"] + r[at:])
    return out


def downgrade_verdicts(doc):
    """The verdicts as the build of the previous layout reads them: this change of layout left them alone."""
    return doc


def is_previous(summary_path):
    with open(summary_path) as f:
        return json.load(f).get("stats", {}).get("schema") == STATS


def upgrade_files(summary_path, series_path):
    """Upgrades the two files of one process in place when they are of the previous layout; True when it did."""
    if not os.path.exists(summary_path) or not is_previous(summary_path):
        return False
    with open(summary_path) as f:
        summary = json.load(f)
    with open(series_path, newline="") as f:
        rows = list(csv.reader(f))
    for p in (summary_path, series_path):
        os.replace(p, p + SUFFIX)
    with open(summary_path, "w") as f:
        json.dump(upgrade_summary(summary), f, indent=1)
        f.write("\n")
    with open(series_path, "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(upgrade_series(rows))
    return True


def main(argv):
    if len(argv) != 4:
        sys.exit(__doc__)
    print("upgraded" if upgrade_files(*argv[1:3]) else "current")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
