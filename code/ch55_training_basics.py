"""Companion code for Chapter 55, "Machine Learning, Neural Networks and Model Training for AI Quality Engineers".

Three small, dependency-free demonstrations (Python 3.10+, standard library only):

  1. Overfitting: train and validation loss per epoch, and where early stopping would stop
  2. Seeds: the same training run with five seeds, and the spread of test accuracy
  3. Data leakage: a feature recorded after the outcome makes test accuracy jump, and a
     single-feature leakage check catches it (with the clean data as the negative control)

The task is a made-up one: will a support ticket escalate? Everything is simulated with a
fixed seed, so the numbers are illustrative and repeatable.

    python ch55_training_basics.py
"""
from __future__ import annotations

import math
import random

SEED = 11
N_SIGNAL, N_NOISE = 4, 30          # four features that matter, thirty that do not


# --------------------------------------------------------------------------- data
def make_rows(n: int, rng: random.Random, leak: bool = False) -> list[tuple[list[float], int]]:
    """Synthetic tickets: a few real signals, many noise features, a noisy label."""
    weights = [1.4, -1.1, 0.9, 0.7]
    rows = []
    for _ in range(n):
        x = [rng.gauss(0, 1) for _ in range(N_SIGNAL + N_NOISE)]
        z = sum(w * v for w, v in zip(weights, x)) + rng.gauss(0, 1.2)
        y = 1 if z > 0 else 0
        if leak:
            # "manager_reply_logged": only filled in after a ticket escalated, so it encodes the label
            x.append(y + rng.gauss(0, 0.15))
        rows.append((x, y))
    return rows


# --------------------------------------------------------------------------- model
def sigmoid(z: float) -> float:
    return 1 / (1 + math.exp(-max(-30.0, min(30.0, z))))


def predict(w: list[float], b: float, x: list[float]) -> float:
    return sigmoid(b + sum(wi * xi for wi, xi in zip(w, x)))


def log_loss(w, b, rows) -> float:
    eps = 1e-9
    return -sum(y * math.log(predict(w, b, x) + eps) + (1 - y) * math.log(1 - predict(w, b, x) + eps)
                for x, y in rows) / len(rows)


def accuracy(w, b, rows) -> float:
    return sum((predict(w, b, x) >= 0.5) == bool(y) for x, y in rows) / len(rows)


def train(rows, epochs: int, lr: float, seed: int, val=None):
    """Logistic regression by stochastic gradient descent. Returns weights and a per-epoch history."""
    rng = random.Random(seed)
    w = [rng.gauss(0, 0.5) for _ in range(len(rows[0][0]))]
    b, history = 0.0, []
    order = list(range(len(rows)))
    for epoch in range(1, epochs + 1):
        rng.shuffle(order)
        for i in order:
            x, y = rows[i]
            g = predict(w, b, x) - y                    # gradient of the loss for this row
            w = [wi - lr * g * xi for wi, xi in zip(w, x)]
            b -= lr * g
        if val is not None:
            history.append((epoch, log_loss(w, b, rows), log_loss(w, b, val)))
    return w, b, history


# --------------------------------------------------------------------------- 1. overfitting
def part1() -> None:
    print("1. Overfitting: 60 training tickets, 34 features (4 real, 30 noise)\n")
    rng = random.Random(SEED)
    tr, va, te = make_rows(60, rng), make_rows(400, rng), make_rows(2000, rng)
    w, b, hist = train(tr, epochs=60, lr=0.05, seed=SEED, val=va)
    print(f"   {'epoch':>5}  {'train loss':>10}  {'validation loss':>15}")
    for epoch, tl, vl in hist:
        if epoch in (1, 3, 5, 10, 20, 40, 60):
            print(f"   {epoch:>5}  {tl:>10.3f}  {vl:>15.3f}")
    best = min(hist, key=lambda h: h[2])
    print(f"\n   Validation loss is lowest at epoch {best[0]} ({best[2]:.3f}); early stopping would stop there.")
    w2, b2, _ = train(tr, epochs=best[0], lr=0.05, seed=SEED)
    print(f"\n   {'model':<20} {'train acc':>9} {'test acc':>9} {'test loss':>10}")
    for name, ww, bb in (("trained 60 epochs", w, b), (f"stopped at epoch {best[0]}", w2, b2)):
        print(f"   {name:<20} {accuracy(ww, bb, tr):>9.0%} {accuracy(ww, bb, te):>9.0%} {log_loss(ww, bb, te):>10.3f}")
    print("   Similar test accuracy, but the 60-epoch model is far more confidently wrong.\n")


# --------------------------------------------------------------------------- 2. seeds
def part2() -> None:
    print("2. Seeds: the same data, five training seeds (1 to 5), test accuracy\n")
    rng = random.Random(SEED + 1)
    te = make_rows(2000, rng)
    for n in (60, 400):
        tr = make_rows(n, rng)
        accs = []
        for s in (1, 2, 3, 4, 5):
            w, b, _ = train(tr, epochs=8, lr=0.05, seed=s)
            accs.append(accuracy(w, b, te))
        print(f"   {n:>3} training tickets: " + "  ".join(f"{a:.1%}" for a in accs)
              + f"   (spread {(max(accs) - min(accs)) * 100:.1f} points)")
    print()


# --------------------------------------------------------------------------- 3. leakage
def leakage_check(rows, threshold: float = 0.95) -> list[tuple[int, float]]:
    """Flag any single feature that, on its own, predicts the label suspiciously well."""
    flagged = []
    for j in range(len(rows[0][0])):
        vals = sorted(rows, key=lambda r: r[0][j])
        best = 0.0
        for cut in range(1, len(vals)):                 # best single threshold, either direction
            left = sum(1 - y for _, y in vals[:cut]) + sum(y for _, y in vals[cut:])
            best = max(best, left / len(vals), 1 - left / len(vals))
        if best >= threshold:
            flagged.append((j, best))
    return flagged


def part3() -> None:
    print("3. Data leakage: add a feature recorded after the outcome\n")
    rng = random.Random(SEED + 2)
    clean_tr, clean_te = make_rows(400, rng), make_rows(2000, rng)
    rng = random.Random(SEED + 2)
    leak_tr, leak_te = make_rows(400, rng, leak=True), make_rows(2000, rng, leak=True)
    for name, tr, te in (("clean", clean_tr, clean_te), ("with leaked feature", leak_tr, leak_te)):
        w, b, _ = train(tr, epochs=8, lr=0.05, seed=SEED)
        print(f"   {name:<20} test accuracy {accuracy(w, b, te):.1%}")
    print()
    for name, tr in (("clean (negative control)", clean_tr), ("with leaked feature", leak_tr)):
        flags = leakage_check(tr)
        text = ", ".join(f"feature {j} alone scores {a:.1%}" for j, a in flags) or "nothing flagged"
        print(f"   leakage check, {name:<25} {text}")
    print("\n   The jump in accuracy is the warning, not the win: feature 34 is only known after escalation.")


if __name__ == "__main__":
    part1()
    part2()
    part3()
