"""Companion code for Chapter 49, "Deterministic Quality Gates for Non-Deterministic Systems".

A deterministic gate over non-deterministic evidence, in two stages plus a simulation
(Python 3.10+, standard library only):

  1. sample: run a stand-in model many times per case and record every result as evidence.
     This is the non-deterministic part. Without --seed the results change on every run,
     as a real model's would.
  2. decide: read the recorded evidence only, apply a written policy and print a verdict,
     its reason and a fingerprint of the evidence and policy. The same evidence and policy
     always give the same verdict and the same fingerprint.

The gate compares a 95% Wilson interval with the threshold: ship if the whole interval is
above it, block if the whole interval is below it, and needs a person if it straddles it.
A naive gate that compares only the observed rate is printed alongside for contrast.

  3. simulate: repeat stage 1 many times and count how often each gate gives each verdict,
     which shows how often a gate's answer depends on the luck of the sample.

The candidates and their true pass rates are invented for the exercise. Evidence files are
written with Unix line endings, so a fingerprint is the same on every operating system.

    python ch49_deterministic_gate.py sample --seed 49
    python ch49_deterministic_gate.py decide
    python ch49_deterministic_gate.py decide      # replay: identical output
    python ch49_deterministic_gate.py sample      # unseeded: new evidence, new numbers
    python ch49_deterministic_gate.py decide
    python ch49_deterministic_gate.py simulate --seed 49
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
from pathlib import Path

EVIDENCE = Path("ch49_evidence")                     # written in the current folder
POLICY = {"metric": "pass_rate", "threshold": 0.90, "confidence": 0.95, "min_runs": 100}
CANDIDATES = {"rc-a": 0.97, "rc-b": 0.80, "rc-c": 0.91}   # true pass rates, unknown to the gate
CASES, RUNS_PER_CASE = 50, 4


def sample(seed: int | None) -> None:
    EVIDENCE.mkdir(exist_ok=True)
    rng = random.Random(seed)
    for name, p in CANDIDATES.items():
        rows = [{"case": c, "run": r, "passed": rng.random() < p}
                for c in range(CASES) for r in range(RUNS_PER_CASE)]
        (EVIDENCE / f"{name}.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows), newline="\n")
    how = f"seed {seed}" if seed is not None else "no seed"
    print(f"recorded {CASES} cases x {RUNS_PER_CASE} runs for {len(CANDIDATES)} candidates ({how})")


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def decide(rows: list[dict]) -> tuple[str, str, str]:
    n, k = len(rows), sum(r["passed"] for r in rows)
    t = POLICY["threshold"]
    if n < POLICY["min_runs"]:
        return "block", f"insufficient evidence: {n} runs, policy needs {POLICY['min_runs']}", "-"
    lo, hi = wilson(k, n)
    verdict = "ship" if lo >= t else "block" if hi < t else "needs a person"
    naive = "ship" if k / n >= t else "block"
    return verdict, f"{k}/{n} = {k / n:.1%}, 95% interval {lo:.1%} to {hi:.1%}", naive


def simulate(seed: int | None, trials: int = 10_000) -> None:
    rng = random.Random(seed)
    n = CASES * RUNS_PER_CASE
    print(f"{trials:,} fresh samples of {n} runs per candidate; threshold {POLICY['threshold']:.0%}")
    print()
    print("            true   interval gate             naive gate")
    print("candidate   rate   ship   person  block      ship   block")
    for name, p in CANDIDATES.items():
        counts = {"ship": 0, "needs a person": 0, "block": 0}
        naive = {"ship": 0, "block": 0}
        for _ in range(trials):
            rows = [{"passed": rng.random() < p} for _ in range(n)]
            verdict, _, quick = decide(rows)
            counts[verdict] += 1
            naive[quick] += 1
        pct = {v: f"{c / trials:6.1%}" for v, c in {**counts, **{"n_" + v: c for v, c in naive.items()}}.items()}
        print(f"{name:9} {p:5.0%}  {pct['ship']} {pct['needs a person']} {pct['block']}    "
              f"{pct['n_ship']} {pct['n_block']}")


def main() -> None:
    args = sys.argv[1:]
    if args[:1] == ["sample"]:
        seed = int(args[args.index("--seed") + 1]) if "--seed" in args else None
        return sample(seed)
    if args[:1] == ["simulate"]:
        return simulate(int(args[args.index("--seed") + 1]) if "--seed" in args else None)
    if args != ["decide"] or not EVIDENCE.exists():
        sys.exit(__doc__)
    policy = json.dumps(POLICY, sort_keys=True).encode()
    print(f"policy: pass rate >= {POLICY['threshold']:.0%} at {POLICY['confidence']:.0%} confidence\n")
    for path in sorted(EVIDENCE.glob("*.jsonl")):
        data = path.read_bytes()
        rows = [json.loads(line) for line in data.splitlines() if line.strip()]
        verdict, reason, naive = decide(rows)
        fingerprint = hashlib.sha256(policy + data).hexdigest()[:12]
        print(f"{path.stem}  {verdict.upper():15} {reason}")
        print(f"      naive gate: {naive:5}   evidence + policy fingerprint {fingerprint}")


if __name__ == "__main__":
    main()
