#!/usr/bin/env python3
"""previous_layout.py: reads the output of a build that wrote the layout before the current one.

A build kept as the reference of a comparison (tools/builds.py) is older than this tree, and the documents its `mdp_peer`
writes (summary, verdicts, statistics, series) have the layout of its time. The run record is of the current layout, so the
runner upgrades the files of such a run in place right after the processes end, keeping each original beside it with the
suffix `.previous-layout`. Only the layout directly before the current one is known; an older one is refused by the schemas.

What changed from that layout to this one (the memory budget):

  statistics, version 14 -> 15   the counters `peers_refused_limit`, `messages_refused_memory` and `window_span_dropped` are new (in the
                                 instance, in every peer, and as columns of the series): a build without a budget refused nothing and
                                 dropped nothing beyond a span, so they are 0; the section `memory` is new: a build without a budget
                                 has no figures of one, and every field of the section reads 0
  summary, verdicts              unchanged

  tools/previous_layout.py SUMMARY.json SERIES.csv    upgrade the files of one process (prints `upgraded` or `current`)
"""
import csv
import json
import os
import sys

SUFFIX = ".previous-layout"
STATS = 14  # the statistics layout before the current one
ADDED = ("peers_refused_limit", "messages_refused_memory", "window_span_dropped")
AFTER = "datagrams_refused_mtu"  # the counter the new ones follow
MEMORY = ("limit_bytes", "region_bytes", "start_ns", "used_bytes", "peers_max", "peers_in_use", "peers_high_water", "peer_unit_bytes",
          "max_message_size", "span", "slots", "slots_in_use", "slots_high_water", "slots_refused", "large_bytes", "large_in_use",
          "large_high_water", "large_refused", "nodes_bytes", "nodes_used", "delivery_entries", "delivery_blocks_refused")
MEMORY_AFTER = "trace"  # the section the new one follows


def _counters(counters):
    out = {}
    for key, value in counters.items():
        out[key] = value
        if key == AFTER:
            out.update({name: 0 for name in ADDED})
    return out


def upgrade_stats(stats):
    out = {}
    for key, value in stats.items():
        if key == "schema":
            out[key] = STATS + 1
        elif key == "counters":
            out[key] = _counters(value)
        elif key == "peers":
            out[key] = [dict(p, counters=_counters(p["counters"])) for p in value]
        else:
            out[key] = value
        if key == MEMORY_AFTER:
            out["memory"] = {name: 0 for name in MEMORY}
    return out


def upgrade_summary(summary):
    if summary.get("stats", {}).get("schema") != STATS:
        return summary
    return dict(summary, stats=upgrade_stats(summary["stats"]))


def upgrade_series(rows):
    """The rows of a series file (lists of text) of the previous layout, as of the current one."""
    header = rows[0]
    at = header.index(AFTER) + 1
    schema = header.index("schema")
    out = [header[:at] + list(ADDED) + header[at:]]
    for r in rows[1:]:
        r = list(r)
        if r[schema] == str(STATS):
            r[schema] = str(STATS + 1)
        out.append(r[:at] + ["0"] * len(ADDED) + r[at:])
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
    if len(argv) != 3:
        sys.exit(__doc__)
    print("upgraded" if upgrade_files(*argv[1:3]) else "current")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
