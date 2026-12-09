#!/usr/bin/env python3
"""previous_layout.py: reads the output of a build that wrote the layout before the current one.

A build kept as the reference of a comparison (tools/builds.py) is older than this tree, and the documents its `mdp_peer`
writes (summary, verdicts, statistics, series) have the layout of its time. The run record is of the current layout, so the
runner upgrades the files of such a run in place right after the processes end, keeping each original beside it with the
suffix `.previous-layout`. Only the layout directly before the current one is known; an older one is refused by the schemas.

What changed from that layout to this one (messages of several blocks as lists of blocks):

  statistics, version 15 -> 16   the section `memory` has the pools of blocks (`block_bytes`, `max_send_message_size`, `blocks_send*`,
                                 `blocks_reassembly*`) and the records' heap as `records_*` where it had the heap of larger messages
                                 (`large_*`): a figure that was in the section before keeps its value, one that is new reads 0 (a build
                                 before had no pools of blocks to count); the section `copies` is new and every field of it reads 0:
                                 a build before did not count the bytes it copied
  summary, verdicts              unchanged

  tools/previous_layout.py SUMMARY.json SERIES.csv    upgrade the files of one process (prints `upgraded` or `current`)
"""
import csv
import json
import os
import sys

SUFFIX = ".previous-layout"
STATS = 15  # the statistics layout before the current one
# The fields of the section `memory` in that layout, and of the group `copies` in this one.
OLD_MEMORY = ("limit_bytes", "region_bytes", "start_ns", "used_bytes", "peers_max", "peers_in_use", "peers_high_water", "peer_unit_bytes",
              "max_message_size", "span", "slots", "slots_in_use", "slots_high_water", "slots_refused", "large_bytes", "large_in_use",
              "large_high_water", "large_refused", "nodes_bytes", "nodes_used", "delivery_entries", "delivery_blocks_refused")
COPIES = ("in_bytes", "placed_bytes", "out_bytes", "linearized_bytes")
NEW_MEMORY = ("limit_bytes", "region_bytes", "start_ns", "used_bytes", "peers_max", "peers_in_use", "peers_high_water", "peer_unit_bytes",
              "max_message_size", "max_send_message_size", "span", "slots", "slots_in_use", "slots_high_water", "slots_refused",
              "block_bytes", "blocks_send", "blocks_send_in_use", "blocks_send_high_water", "blocks_send_refused", "blocks_reassembly",
              "blocks_reassembly_in_use", "blocks_reassembly_high_water", "blocks_reassembly_refused", "records_bytes",
              "records_in_use", "records_high_water", "records_refused", "nodes_bytes", "nodes_used", "delivery_entries",
              "delivery_blocks_refused")
AFTER = "memory"  # the section the new one follows


def upgrade_stats(stats):
    out = {}
    for key, value in stats.items():
        if key == "schema":
            out[key] = STATS + 1
        elif key == "memory":
            out[key] = {name: value.get(name, 0) for name in NEW_MEMORY}
        else:
            out[key] = value
        if key == AFTER:
            out["copies"] = {name: 0 for name in COPIES}
    return out


def upgrade_summary(summary):
    if summary.get("stats", {}).get("schema") != STATS:
        return summary
    return dict(summary, stats=upgrade_stats(summary["stats"]))


def upgrade_series(rows):
    """The rows of a series file (lists of text) of the previous layout, as of the current one: the columns are the same, the
    layout number is not."""
    header = rows[0]
    schema = header.index("schema")
    out = [header]
    for r in rows[1:]:
        r = list(r)
        if r[schema] == str(STATS):
            r[schema] = str(STATS + 1)
        out.append(r)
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
