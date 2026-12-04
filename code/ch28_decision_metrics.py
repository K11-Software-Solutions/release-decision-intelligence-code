"""Companion code for Chapter 28, "Adopting and Governing Release Decision Intelligence in Your Team".

Reads a folder of Release Gate decision records (release-decision.json) collected during a
report-only ("shadow") period and prints the numbers a team needs to decide when to enforce:

  1. every decision: verdict, policy version and the rules that drove it
  2. how many jobs each --fail-on level would have failed
  3. which rules fire most often
  4. optional: how often the gate agreed with the team's own call

Python 3.10+, standard library only.

    python ch28_decision_metrics.py DECISION_DIR [--team-calls calls.csv]

calls.csv has two columns, label and team_call, where team_call is one of
ship, ship_with_conditions, needs_human or block: what the team decided without the gate.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

ORDER = ["ship", "ship_with_conditions", "needs_human", "block"]
FAIL_LEVELS = {                     # --fail-on level -> verdicts that fail the CI job
    "never": set(),
    "block": {"block"},
    "needs-human": {"block", "needs_human"},
    "conditions": {"block", "needs_human", "ship_with_conditions"},
}
DRIVING = {"block", "needs_human", "conditional"}   # outcomes above a note


def load(folder: Path) -> list[dict]:
    records = []
    for path in sorted(folder.rglob("release-decision.json")):
        with path.open(encoding="utf-8") as f:
            records.append(json.load(f))
    return records


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", type=Path)
    ap.add_argument("--team-calls", type=Path)
    args = ap.parse_args()
    records = load(args.folder)
    if not records:
        raise SystemExit(f"No release-decision.json files under {args.folder}")

    print(f"1. Decisions in the log: {len(records)}\n")
    print(f"   {'label':14}{'verdict':23}{'policy':14}rules that fired (above a note)")
    for d in records:
        driving = sorted({f["rule"] for f in d["findings"] if f["outcome"] in DRIVING})
        print(f"   {d['label']:14}{d['verdict']:23}{d['policy']['sha256'][:12]:14}"
              f"{', '.join(driving) or '-'}")

    print("\n2. CI jobs each --fail-on level would have failed\n")
    for level, failing in FAIL_LEVELS.items():
        n = sum(d["verdict"] in failing for d in records)
        print(f"   --fail-on {level:12} {n} of {len(records)}")

    print("\n3. Rules that fired above a note, most frequent first\n")
    freq = Counter(f["rule"] for d in records for f in d["findings"] if f["outcome"] in DRIVING)
    for rule, n in freq.most_common():
        print(f"   {rule:34} {n}")

    if args.team_calls:
        with args.team_calls.open(encoding="utf-8", newline="") as f:
            calls = {row["label"]: row["team_call"].strip() for row in csv.DictReader(f)}
        print("\n4. Gate vs the team's own call\n")
        agree = compared = 0
        for d in records:
            team = calls.get(d["label"])
            if team is None:
                continue
            compared += 1
            gate = d["verdict"]
            if gate == team:
                agree += 1
                note = "agree"
            elif ORDER.index(gate) > ORDER.index(team):
                note = "gate stricter: tune the rule, or find out what the team missed"
            else:
                note = "gate looser: add evidence or a rule before enforcing"
            print(f"   {d['label']:14} gate {gate:22} team {team:22} {note}")
        if compared:
            print(f"\n   Agreement: {agree} of {compared}")


if __name__ == "__main__":
    main()
