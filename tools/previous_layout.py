#!/usr/bin/env python3
"""previous_layout.py: reads the output of a build that wrote the layout before the current one.

A build kept as the reference of a comparison (tools/builds.py) is older than this tree, and the documents its `mdp_peer`
writes (summary, verdicts, statistics, series) have the layout of its time. The run record is of the current layout, so the
runner upgrades the files of such a run in place right after the processes end, keeping each original beside it with the
suffix `.previous-layout`. Only the layout directly before the current one is known; an older one is refused by the schemas.

What changed from that layout to this one (one confirmation of each message instead of two):

  statistics, version 12 -> 13   the counter `messages_confirmed_received` is `messages_confirmed`; `messages_confirmed_delivered` and
                                 `messages_delivery_timed_out` are gone (in the instance, in every peer, and as columns of the series)
  summary, version 3 -> 4        `tx_delivered_confirmed` and `tx_delivery_timed_out` are gone
  verdicts, version 1 -> 2       the evidence `lib_confirmed_received` is `lib_confirmed`

  tools/previous_layout.py SUMMARY.json SERIES.csv VERDICTS.json    upgrade the three files of one process (prints `upgraded` or `current`)
"""
import csv
import json
import os
import sys

SUFFIX = ".previous-layout"
SUMMARY, STATS, VERDICTS = 3, 12, 1  # the layout before the current one
RENAMED = {"messages_confirmed_received": "messages_confirmed"}
DROPPED = ("messages_confirmed_delivered", "messages_delivery_timed_out")
SUMMARY_DROPPED = ("tx_delivered_confirmed", "tx_delivery_timed_out")


def _counters(counters):
    return {RENAMED.get(k, k): v for k, v in counters.items() if k not in DROPPED}


def upgrade_stats(stats):
    stats = dict(stats, schema=STATS + 1, counters=_counters(stats["counters"]))
    stats["peers"] = [dict(p, counters=_counters(p["counters"])) for p in stats["peers"]]
    return stats


def upgrade_summary(summary):
    out = {k: v for k, v in summary.items() if k not in SUMMARY_DROPPED}
    out["schema"] = SUMMARY + 1
    if "stats" in out and out["stats"].get("schema") == STATS:
        out["stats"] = upgrade_stats(out["stats"])
    return out


def upgrade_verdicts(doc):
    out = dict(doc, verdict_schema=VERDICTS + 1)
    out["evidence"] = {("lib_confirmed" if k == "lib_confirmed_received" else k): v for k, v in doc["evidence"].items()}
    return out


def downgrade_verdicts(doc):
    """The document as the build of the previous layout reads it (to have that build evaluate its evidence again)."""
    out = dict(doc, verdict_schema=VERDICTS)
    out["evidence"] = {("lib_confirmed_received" if k == "lib_confirmed" else k): v for k, v in doc["evidence"].items()}
    return out


def upgrade_series(rows):
    """The rows of a series file (lists of text) of the previous layout, as of the current one."""
    header = rows[0]
    keep = [i for i, c in enumerate(header) if c not in DROPPED]
    schema = header.index("schema")
    out = [[RENAMED.get(header[i], header[i]) for i in keep]]
    for r in rows[1:]:
        r = list(r)
        if r[schema] == str(STATS):
            r[schema] = str(STATS + 1)
        out.append([r[i] for i in keep])
    return out


def is_previous(summary_path):
    with open(summary_path) as f:
        return json.load(f).get("schema") == SUMMARY


def upgrade_files(summary_path, series_path, verdicts_path):
    """Upgrades the three files of one process in place when they are of the previous layout; True when it did."""
    if not os.path.exists(summary_path) or not is_previous(summary_path):
        return False
    with open(summary_path) as f:
        summary = json.load(f)
    with open(verdicts_path) as f:
        verdicts = json.load(f)
    with open(series_path, newline="") as f:
        rows = list(csv.reader(f))
    for p in (summary_path, series_path, verdicts_path):
        os.replace(p, p + SUFFIX)
    with open(summary_path, "w") as f:
        json.dump(upgrade_summary(summary), f, indent=1)
        f.write("\n")
    with open(verdicts_path, "w") as f:
        json.dump(upgrade_verdicts(verdicts), f, indent=1)
        f.write("\n")
    with open(series_path, "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(upgrade_series(rows))
    return True


def main(argv):
    if len(argv) != 4:
        sys.exit(__doc__)
    print("upgraded" if upgrade_files(*argv[1:]) else "current")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
