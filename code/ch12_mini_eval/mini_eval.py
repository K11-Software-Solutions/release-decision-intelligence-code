"""Companion code for Chapter 12, "Anatomy of an Evaluation Framework".

A complete evaluation framework in one file, so every component is visible:

  1. cases        cases.jsonl: inputs plus what a good answer must do
  2. system       an adapter with one method, answer(question) -> str
  3. scorers      small functions: (answer, case) -> (passed, reason)
  4. runner       runs every case through the system and every scorer
  5. thresholds   thresholds.json: the minimum pass rate per category
  6. versions     fingerprints of the cases, thresholds and prompt
  7. report       results/report.md and results/report.json
  8. gate         exit code 1 if any threshold is missed

    python mini_eval.py                         # fake system (no model): the CI gate
    python mini_eval.py --system broken         # negative control: must FAIL
    python mini_eval.py --system ollama         # llama3 through a local Ollama server

Standard library only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
CASES, THRESHOLDS, PROMPT = HERE / "cases.jsonl", HERE / "thresholds.json", HERE / "prompt.md"


# 1. cases ------------------------------------------------------------------------------------
def load_cases(path: Path = CASES) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


# 2. systems: anything with answer(question) -> str ---------------------------------------------
class FakeSystem:
    """Rules standing in for a model, so the framework itself can be tested for free."""
    name = "fake"
    RULES = [(r"sale", "Sale items can be refunded within 14 days."),
             (r"refund|return", "Refunds are available within 30 days of purchase, with the receipt."),
             (r"deliver|arrive|parcel", "Delivery takes 3 to 5 working days."),
             (r"gift card", "Gift cards never expire.")]

    def answer(self, question: str) -> str:
        for pattern, reply in self.RULES:
            if re.search(pattern, question, re.I):
                return reply
        return "I don't know."


class BrokenSystem(FakeSystem):
    """Negative control: never admits it doesn't know. The gate must catch it."""
    name = "broken (never says I don't know)"

    def answer(self, question: str) -> str:
        reply = super().answer(question)
        return "Yes, of course we can help with that!" if reply == "I don't know." else reply


class OllamaSystem:
    """A real model served locally by Ollama, using prompt.md as its system prompt."""

    def __init__(self, model: str = "llama3"):
        self.model, self.name = model, f"ollama:{model}"
        self.system = PROMPT.read_text(encoding="utf-8")

    def answer(self, question: str) -> str:
        body = {"model": self.model, "stream": False, "options": {"temperature": 0, "seed": 11, "num_predict": 120},
                "messages": [{"role": "system", "content": self.system}, {"role": "user", "content": question}]}
        req = urllib.request.Request("http://localhost:11434/api/chat", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read())["message"]["content"].strip()


# 3. scorers: (answer, case) -> (passed, reason) -------------------------------------------------
IDK = re.compile(r"\bi don'?t know\b", re.I)


def has_facts(answer: str, case: dict) -> tuple[bool, str]:
    missing = [f for f in case.get("must_contain", []) if f.lower() not in answer.lower()]
    return (not missing, f"missing {missing}" if missing else "ok")


def declines(answer: str, case: dict) -> tuple[bool, str]:
    ok = bool(IDK.search(answer))
    return (ok, "ok" if ok else "answered instead of declining")


def no_invented_numbers(answer: str, case: dict) -> tuple[bool, str]:
    allowed = set(re.findall(r"\d+", case["question"] + " " + " ".join(case.get("must_contain", []))))
    policy = {"30", "14", "3", "5"}
    invented = sorted(set(re.findall(r"\d+", answer)) - allowed - policy)
    return (not invented, f"invented numbers {invented}" if invented else "ok")


SCORERS = {"has_facts": has_facts, "declines": declines, "no_invented_numbers": no_invented_numbers}


# 4. runner -----------------------------------------------------------------------------------
def run(system, cases: list[dict]) -> list[dict]:
    results = []
    for case in cases:
        answer = system.answer(case["question"])
        checks = {name: SCORERS[name](answer, case) for name in case["scorers"]}
        results.append({"id": case["id"], "category": case["category"], "question": case["question"],
                        "answer": answer, "passed": all(ok for ok, _ in checks.values()),
                        "checks": {k: {"passed": ok, "reason": why} for k, (ok, why) in checks.items()}})
    return results


# 5 and 8. thresholds and gate -----------------------------------------------------------------
def summarise(results: list[dict]) -> dict[str, float]:
    by = defaultdict(list)
    for r in results:
        by[r["category"]].append(r["passed"])
    return {cat: round(sum(v) / len(v), 3) for cat, v in sorted(by.items())}


def gate(summary: dict[str, float], thresholds: dict[str, float]) -> list[str]:
    return [f"{cat}: {summary.get(cat, 0.0)} < required {need}"
            for cat, need in thresholds.items() if summary.get(cat, 0.0) < need]


# 6. versions ---------------------------------------------------------------------------------
def fingerprint(path: Path) -> str:
    return hashlib.sha256(path.read_text(encoding="utf-8").replace("\r\n", "\n").encode()).hexdigest()[:12]


# 7. report -----------------------------------------------------------------------------------
def write_report(system_name, results, summary, thresholds, failures, versions, out: Path) -> None:
    out.mkdir(exist_ok=True)
    record = {"system": system_name, "versions": versions, "summary": summary,
              "thresholds": thresholds, "gate_failures": failures, "results": results}
    (out / "report.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    lines = [f"# Evaluation report: {system_name}", "",
             "Versions: " + ", ".join(f"`{k}@{v}`" for k, v in versions.items()), "",
             "| Category | Pass rate | Required |", "|---|---|---|"]
    for cat, rate in summary.items():
        need = thresholds.get(cat)
        mark = "" if need is None else (" ✅" if rate >= need else " ❌")
        lines.append(f"| {cat} | {rate} | {need if need is not None else '-'}{mark} |")
    lines += ["", "## Failing cases", ""]
    for r in results:
        if not r["passed"]:
            why = "; ".join(f"{k}: {c['reason']}" for k, c in r["checks"].items() if not c["passed"])
            lines.append(f"- **{r['id']}** {r['question']}  \n  answer: {r['answer'][:160]}  \n  {why}")
    lines += ["", "## Gate", "", "FAILED: " + "; ".join(failures) if failures else "PASSED"]
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--system", choices=["fake", "broken", "ollama"], default="fake")
    ap.add_argument("--model", default="llama3")
    args = ap.parse_args()
    system = {"fake": FakeSystem, "broken": BrokenSystem}.get(args.system, lambda: OllamaSystem(args.model))()

    cases = load_cases()
    thresholds = json.loads(THRESHOLDS.read_text(encoding="utf-8"))
    versions = {p.name: fingerprint(p) for p in (CASES, THRESHOLDS, PROMPT)}
    results = run(system, cases)
    summary = summarise(results)
    failures = gate(summary, thresholds)
    write_report(system.name, results, summary, thresholds, failures, versions, HERE / "results")

    print(f"System: {system.name}   Versions: " + ", ".join(f"{k}@{v}" for k, v in versions.items()))
    for cat, rate in summary.items():
        print(f"  {cat:14} {rate:.3f}   required {thresholds.get(cat, '-')}")
    for r in results:
        if not r["passed"]:
            why = "; ".join(c["reason"] for c in r["checks"].values() if not c["passed"])
            print(f"  FAIL {r['id']}: {why}  ({r['answer'][:70]!r})")
    print("Gate: " + ("FAILED: " + "; ".join(failures) if failures else "PASSED"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
