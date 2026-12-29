#!/usr/bin/env python3
"""Cross-check raw/ against Club Football Match Data (see SOURCES.md).

    python3 check.py path/to/Matches.csv

Fails if any match held by both sources has a different score.
"""
import csv
import datetime as dt
import pathlib
import sys

import build
from clubs import team


def key(day, home, away):
    return day, home.replace("'", ""), away.replace("'", "")


def main(path):
    other = {}
    with open(path, encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["Division"] in build.DIVISIONS:
                match = key(dt.date.fromisoformat(row["MatchDate"]), team(row["HomeTeam"]), team(row["AwayTeam"]))
                other[match] = (int(float(row["FTHome"])), int(float(row["FTAway"])))
    matches, _, _ = build.load(build.ROOT / "raw", dt.date.today())
    start, end = min(m[0] for m in other), max(m[0] for m in other)
    ours = {key(m.day, m.home, m.away): (m.home_goals, m.away_goals)
            for m in matches if start <= m.day <= end}
    both = ours.keys() & other.keys()
    different = sorted(k for k in both if ours[k] != other[k])
    print(f"{start} to {end}: {len(both)} matches in both, {len(different)} with different scores, "
          f"{len(ours.keys() - other.keys())} only in football-data, "
          f"{len(other.keys() - ours.keys())} only in the other source")
    for k in different:
        print(f"  {k[0]} {k[1]} v {k[2]}: {ours[k]} against {other[k]}")
    return 1 if different else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(pathlib.Path(sys.argv[1])))
