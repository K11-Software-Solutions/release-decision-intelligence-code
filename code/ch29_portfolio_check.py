"""Companion code for Chapter 29, "Your Career in AI Quality Engineering and Governance".

A release gate for your portfolio. It reads a project folder (your fork of a lab, or your own
project) and reports, like a release decision, whether a reviewer will find the evidence they
look for: what the project is, how to run it, how it is tested, results, limitations, CI, and
no secrets committed.

The checks are simple text heuristics. They tell you what a reader can find quickly, not
whether the work is good. Python 3.10+, standard library only.

    python ch29_portfolio_check.py PROJECT_DIR
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache", "dist", "build"}
TEXT_SUFFIXES = {".py", ".js", ".ts", ".md", ".txt", ".yml", ".yaml", ".json", ".toml", ".cfg",
                 ".ini", ".env", ".java", ".sh", ".ps1"}

# What a reviewer looks for in the README: (check, outcome if missing, words that count as found)
README_CHECKS = [
    ("says what it is and who it is for", "block", ["what it is", "who it is for", "who it's for", "this project", "this repo", "this lab"]),
    ("explains how to run it", "block", ["how to run", "quick start", "quickstart", "getting started", "pip install", "run it"]),
    ("shows the architecture", "condition", ["architecture", "diagram", "how it works", "flow"]),
    ("explains the test strategy", "block", ["test strategy", "what is tested", "what we test", "risk", "tested"]),
    ("reports results with numbers", "condition", ["results", "score", "pass", "%"]),
    ("states limitations", "block", ["limitation", "known issue", "what it does not", "not yet", "caveat"]),
    ("tests its own checks (negative control)", "condition", ["negative control", "planted", "deliberately broken", "must fail"]),
]

SECRET_PATTERNS = [
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("API key (sk-...)", re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{20,}")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b")),
]


def files(root: Path):
    for p in root.rglob("*"):
        if p.is_file() and not any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            yield p


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    root = Path(sys.argv[1]).resolve()
    all_files = list(files(root))
    rel = [p.relative_to(root).as_posix() for p in all_files]
    findings: list[tuple[str, str]] = []           # (outcome, message)

    readme = next((p for p in all_files if p.parent == root and p.name.lower() == "readme.md"), None)
    text = readme.read_text(encoding="utf-8", errors="ignore").lower() if readme else ""
    if not readme:
        findings.append(("block", "No README.md: a reviewer has nothing to start from"))
    else:
        for name, outcome, words in README_CHECKS:
            if not any(w in text for w in words):
                findings.append((outcome, f"README never {name}"))

    tests = [r for r in rel if re.search(r"(^|/)(tests?/|test_[^/]*\.py$|[^/]*_test\.py$|[^/]*\.spec\.[jt]s$)", r)]
    if not tests:
        findings.append(("block", "No test files found"))
    ci = [r for r in rel if r.startswith(".github/workflows/") or r in (".gitlab-ci.yml", "Jenkinsfile")]
    if not ci:
        findings.append(("condition", "No CI workflow: nobody can see the tests pass"))
    if not any(r.lower().startswith("license") for r in rel):
        findings.append(("condition", "No LICENSE file: others can't reuse or build on it"))

    for p, r in zip(all_files, rel):
        if p.name == ".env" or p.name.endswith(".pem"):
            findings.append(("block", f"Committed secret-like file: {r}"))
            continue
        if p.suffix.lower() in TEXT_SUFFIXES and p.stat().st_size < 2_000_000:
            body = p.read_text(encoding="utf-8", errors="ignore")
            for label, pat in SECRET_PATTERNS:
                if pat.search(body):
                    findings.append(("block", f"Possible {label} in {r}"))

    blocks = [m for o, m in findings if o == "block"]
    conds = [m for o, m in findings if o == "condition"]
    verdict = "BLOCK" if blocks else ("SHIP WITH CONDITIONS" if conds else "SHIP")
    print(f"Portfolio check: {root.name}")
    print(f"  {len(all_files)} files, {len(tests)} test files, {len(ci)} CI workflow(s), "
          f"README {'found' if readme else 'missing'}")
    print(f"  Verdict: {verdict}  ({len(blocks)} blocker(s), {len(conds)} condition(s))")
    for m in blocks:
        print(f"    BLOCK      {m}")
    for m in conds:
        print(f"    CONDITION  {m}")


if __name__ == "__main__":
    main()
