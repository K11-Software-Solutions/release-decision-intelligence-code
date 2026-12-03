"""Run the print example on synthetic results. Requires only Python 3.10+."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
case_ids = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
env = dict(os.environ, GITHUB_SHA="abc123", GITHUB_RUN_ID="42", GITHUB_RUN_ATTEMPT="1")

with TemporaryDirectory() as temp:
    folder = Path(temp)
    report_file, manifest_file = folder / "report.json", folder / "manifest.json"
    manifest_file.write_text(json.dumps(case_ids), encoding="utf-8")
    clean = {"schema": "rdi-example/1", "sha": "abc123", "run": "42", "attempt": "1",
             "finished_at": datetime.now(timezone.utc).isoformat(), "cases": dict.fromkeys(case_ids, "pass")}
    if len(sys.argv) == 2:
        # Provide run identity and time for this local exercise only.
        cases = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        report_file.write_text(json.dumps({**clean, "cases": cases}), encoding="utf-8")
        raise SystemExit(subprocess.run([sys.executable, str(HERE / "check_evidence.py"),
                                         str(report_file), str(manifest_file)], env=env).returncode)
    if len(sys.argv) != 1:
        raise SystemExit("Usage: python demo_gate.py [case-results.json]")
    trials = [
        ("all clear", {}, "ship"),
        ("one high", {"cases": {**clean["cases"], "redaction": "high"}}, "block"),
        ("review", {"cases": {**clean["cases"], "handoff": "inconclusive"}}, "needs_human"),
        ("condition", {"cases": {**clean["cases"], "answer-quality": "medium"}}, "ship_with_conditions"),
        ("missing case", {"cases": {"redaction": "pass"}}, "block"),
        ("wrong commit", {"sha": "old"}, "block"),
        ("old attempt", {"attempt": "0"}, "block"),
        ("stale", {"finished_at": "2000-01-01T00:00:00Z"}, "block"),
        ("unknown result", {"cases": dict.fromkeys(case_ids, "skipped")}, "block"),
        ("missing file", None, "block"),
    ]
    for label, overrides, expected in trials:
        if overrides is None:
            report_file.unlink(missing_ok=True)
        else:
            report_file.write_text(json.dumps({**clean, **overrides}), encoding="utf-8")
        result = subprocess.run([sys.executable, str(HERE / "check_evidence.py"),
                                 str(report_file), str(manifest_file)], capture_output=True, text=True, env=env)
        print(label, result.stdout.strip(), sep=" | ")
        if result.returncode != int(expected != "ship") or not result.stdout.startswith(expected + ":"):
            raise SystemExit("unexpected gate result")
