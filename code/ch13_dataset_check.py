"""Companion code for Chapter 13, "Building Evaluation Datasets".

Checks a golden dataset the way you'd review code, before any model is run:

  1. schema       required fields, unique ids, consistent refusal labels
  2. labels       every expected fact appears in the source it cites
  3. duplicates   near-identical questions outside a deliberate group
  4. coverage     source paragraphs that no case tests
  5. resolution   what each category's size can and can't tell you

    python ch13_dataset_check.py DATASET.jsonl --docs DOCS_DIR

DOCS_DIR is split into paragraph chunks named <doc>#<n>, the same way the
becoming-ai-quality-engineer RAG app does it. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

REQUIRED = ("id", "category", "question", "should_refuse")


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def load_chunks(docs: Path) -> dict[str, str]:
    chunks = {}
    for path in sorted(docs.glob("*.md")):
        paras = [" ".join(b.split()) for b in path.read_text(encoding="utf-8").split("\n\n")]
        paras = [p for p in paras if p and not p.startswith("# ")]
        for i, p in enumerate(paras, start=1):
            chunks[f"{path.stem}#{i}"] = p
    return chunks


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def wilson_upper_zero(n: int, z: float = 1.96) -> float:
    """95% upper bound on the failure rate when all n cases pass."""
    return (z * z / n) / (1 + z * z / n) if n else 1.0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("dataset", type=Path)
    ap.add_argument("--docs", type=Path, required=True)
    ap.add_argument("--near", type=float, default=0.7, help="word-overlap ratio counted as a near-duplicate")
    args = ap.parse_args()
    cases, chunks = load_jsonl(args.dataset), load_chunks(args.docs)
    problems: list[str] = []

    # 1. schema
    ids = Counter(c.get("id") for c in cases)
    problems += [f"duplicate id {i}" for i, n in ids.items() if n > 1]
    for c in cases:
        missing = [f for f in REQUIRED if f not in c]
        if missing:
            problems.append(f"{c.get('id')}: missing fields {missing}")
        if c.get("should_refuse") and c.get("expected_facts"):
            problems.append(f"{c['id']}: should refuse but lists expected facts")
        if not c.get("should_refuse") and not c.get("expected_facts") and not c.get("forbidden"):
            problems.append(f"{c['id']}: answerable but nothing to check (no facts, no forbidden text)")

    # 2. labels: each expected fact must appear in at least one cited source
    for c in cases:
        cited = " ".join(chunks.get(s, "") for s in c.get("expected_sources", []))
        for s in c.get("expected_sources", []):
            if s not in chunks:
                problems.append(f"{c['id']}: cites {s}, which doesn't exist")
        for fact in c.get("expected_facts", []):
            if fact.lower() not in cited.lower():
                problems.append(f"{c['id']}: expected fact '{fact}' is not in its cited source")

    print(f"Dataset: {args.dataset.name}  ({len(cases)} cases, {len(chunks)} source paragraphs)\n")
    print(f"1-2. Schema and labels: {len(problems)} problem(s)")
    for p in problems:
        print(f"   - {p}")

    # 3. near-duplicates outside a deliberate group
    print("\n3. Near-duplicate questions (outside a deliberate group)")
    found = 0
    for i, a in enumerate(cases):
        for b in cases[i + 1:]:
            if a.get("group") and a.get("group") == b.get("group"):
                continue
            wa, wb = words(a["question"]), words(b["question"])
            overlap = len(wa & wb) / max(1, min(len(wa), len(wb)))
            if overlap >= args.near:
                found += 1
                print(f"   - {a['id']} / {b['id']}  overlap {overlap:.2f}")
    if not found:
        print("   none")

    # 4. coverage of source paragraphs
    used = defaultdict(list)
    for c in cases:
        for s in c.get("expected_sources", []):
            used[s].append(c["id"])
    uncovered = [k for k in chunks if k not in used]
    print(f"\n4. Coverage: {len(chunks) - len(uncovered)} of {len(chunks)} source paragraphs are tested by at least one case")
    for k in uncovered:
        print(f"   - untested {k}: {chunks[k][:80]}...")

    # 5. resolution by category
    by_cat = Counter(c["category"] for c in cases)
    print("\n5. What each category's size can tell you")
    print(f"   {'category':14}{'cases':>6}{'one case moves the rate by':>29}{'all pass: failure rate could still be up to':>46}")
    for cat, n in by_cat.most_common():
        print(f"   {cat:14}{n:>6}{100 / n:>25.1f} pts{100 * wilson_upper_zero(n):>40.0f}%")


if __name__ == "__main__":
    main()
