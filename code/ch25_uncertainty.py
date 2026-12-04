"""Companion code for Chapter 25, "Decisions Under Uncertainty and Confidence Engineering".

Three small, dependency-free demonstrations (Python 3.10+, standard library only):

  1. What "zero failures in n runs" really tells you (rule of three, Wilson interval)
  2. Calibration: does an agent's confidence match how often it is right? (ECE)
  3. One threshold vs type-stratified conformal thresholds for human escalation

Everything is simulated with a fixed seed, so the numbers are illustrative and repeatable.
They demonstrate the methods; they do not reproduce any paper's results.

    python ch25_uncertainty.py
"""
from __future__ import annotations

import math
import random

SEED = 11


# --------------------------------------------------------------------------- 1. zero in n
def wilson(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson score interval for a proportion."""
    if n == 0:
        return (0.0, 1.0)
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def part1() -> None:
    print("1. Zero failures in n runs: how high could the true failure rate still be?\n")
    print(f"   {'runs':>6}  {'rule of three':>14}  {'Wilson 95% upper':>17}")
    for n in (10, 30, 100, 300, 1000):
        print(f"   {n:>6}  {3 / n:>14.3f}  {wilson(0, n)[1]:>17.3f}")
    rng = random.Random(SEED)
    true_rate, n, trials = 0.01, 30, 10_000
    zero = sum(all(rng.random() >= true_rate for _ in range(n)) for _ in range(trials))
    print(f"\n   A gate that truly fails 1% of the time showed 0 failures in {n} runs "
          f"in {zero / trials:.0%} of {trials:,} simulated trials.\n")


# --------------------------------------------------------------------------- 2. calibration
def ece(conf: list[float], correct: list[int], bins: int = 10) -> float:
    """Expected calibration error: average gap between confidence and accuracy, by bin."""
    total, err = len(conf), 0.0
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        idx = [i for i, c in enumerate(conf) if lo <= c < hi or (b == bins - 1 and c == 1.0)]
        if idx:
            avg_c = sum(conf[i] for i in idx) / len(idx)
            acc = sum(correct[i] for i in idx) / len(idx)
            err += len(idx) / total * abs(avg_c - acc)
    return err


def binned_recalibration(conf_fit, correct_fit, conf_apply, bins: int = 10):
    """Replace each confidence with the observed accuracy of its bin (fitted on separate data)."""
    acc_by_bin = {}
    for b in range(bins):
        idx = [i for i, c in enumerate(conf_fit) if int(min(c, 0.999) * bins) == b]
        acc_by_bin[b] = sum(correct_fit[i] for i in idx) / len(idx) if idx else (b + 0.5) / bins
    return [acc_by_bin[int(min(c, 0.999) * bins)] for c in conf_apply]


def simulate_overconfident_agent(rng: random.Random, n: int):
    """An agent whose stated confidence is higher than its real accuracy."""
    conf, correct = [], []
    for _ in range(n):
        true_p = rng.betavariate(6, 2)                  # how likely this verdict really is right
        stated = min(0.999, true_p + 0.45 * (1 - true_p) + rng.gauss(0, 0.03))
        conf.append(max(0.0, stated))
        correct.append(1 if rng.random() < true_p else 0)
    return conf, correct


def part2() -> None:
    print("2. Calibration: is the agent's confidence honest?\n")
    rng = random.Random(SEED)
    fit_c, fit_y = simulate_overconfident_agent(rng, 4000)
    test_c, test_y = simulate_overconfident_agent(rng, 4000)
    before = ece(test_c, test_y)
    after = ece(binned_recalibration(fit_c, fit_y, test_c), test_y)
    mean_conf = sum(test_c) / len(test_c)
    acc = sum(test_y) / len(test_y)
    print(f"   average stated confidence {mean_conf:.2f}, actual accuracy {acc:.2f}")
    print(f"   ECE before recalibration: {before:.3f}")
    print(f"   ECE after recalibration (fitted on separate data): {after:.3f}\n")


# --------------------------------------------------------------------------- 3. conformal
def conformal_threshold(defect_scores: list[float], alpha: float) -> float:
    """Split-conformal threshold: escalate any verdict whose 'safe' score is at or below it.

    Chosen so that, on new data like the calibration set, at most alpha of real defects
    score above the threshold (and so are missed), with the finite-sample correction.
    """
    s = sorted(defect_scores)
    n = len(s)
    k = math.ceil((n + 1) * (1 - alpha))               # rank of the (1 - alpha) quantile
    return s[min(k, n) - 1]


def simulate_verdicts(rng: random.Random, n: int):
    """Each verdict: (type, is_defect, safe_score). The agent's 'safe' score is higher when it
    thinks the change is fine. DATA uncertainty is honest; SCOPE uncertainty (missing domain
    knowledge) is overconfident: real defects often still get high safe scores."""
    rows = []
    for _ in range(n):
        kind = "DATA" if rng.random() < 0.5 else "SCOPE"
        defect = rng.random() < 0.2
        if kind == "DATA":
            score = rng.betavariate(2, 5) if defect else rng.betavariate(5, 2)
        else:
            score = rng.betavariate(4, 4) if defect else rng.betavariate(6, 2)
        rows.append((kind, defect, score))
    return rows


def evaluate(rows, thresholds: dict[str, float]):
    esc = sum(1 for k, _, s in rows if s <= thresholds[k])
    out = {"escalation_rate": esc / len(rows)}
    for kind in ("DATA", "SCOPE"):
        defects = [s for k, d, s in rows if k == kind and d]
        out[f"missed_{kind}"] = sum(1 for s in defects if s > thresholds[kind]) / len(defects)
    return out


def part3(alpha: float = 0.10) -> None:
    print(f"3. When to ask a person: one threshold vs one per uncertainty type "
          f"(target: miss at most {alpha:.0%} of real defects)\n")
    rng = random.Random(SEED)
    repeats, n = 200, 2000                       # 200 fresh calibration and test sets
    keys = ("escalation_rate", "missed_DATA", "missed_SCOPE")
    sums = {"single": dict.fromkeys(keys, 0.0), "strat": dict.fromkeys(keys, 0.0)}
    for _ in range(repeats):
        calib, test = simulate_verdicts(rng, n), simulate_verdicts(rng, n)
        pooled = conformal_threshold([s for _, d, s in calib if d], alpha)
        per_type = {k: conformal_threshold([s for kk, d, s in calib if kk == k and d], alpha)
                    for k in ("DATA", "SCOPE")}
        for name, th in (("single", {"DATA": pooled, "SCOPE": pooled}), ("strat", per_type)):
            r = evaluate(test, th)
            for k in keys:
                sums[name][k] += r[k]
    avg = {name: {k: v / repeats for k, v in d.items()} for name, d in sums.items()}

    print(f"   Averages over {repeats} independent runs of {n:,} calibration and {n:,} test verdicts:\n")
    print(f"   {'':22}{'escalated':>10}{'missed DATA':>13}{'missed SCOPE':>14}")
    for name, label in (("single", "one threshold"), ("strat", "one per type")):
        a = avg[name]
        print(f"   {label:22}{a['escalation_rate']:>10.1%}{a['missed_DATA']:>13.1%}"
              f"{a['missed_SCOPE']:>14.1%}")
    print("\n   One threshold meets the target on average across all defects, but splits it")
    print("   unevenly: it over-escalates one type and misses too many of the other. Per-type")
    print("   thresholds hold the target for each type separately, on average. Any single run")
    print("   can land a little above or below it: the guarantee is about the average.\n")


if __name__ == "__main__":
    part1()
    part2()
    part3()
