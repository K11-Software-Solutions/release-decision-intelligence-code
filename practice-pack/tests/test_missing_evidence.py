"""Regression tests: a decision must not be approved when required evidence is missing.

Run from the practice pack folder:  python tests/test_missing_evidence.py
"""
import csv
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACK = Path(__file__).resolve().parents[1]


def run(lab, edit=None):
    """Run a lab on a copy of the data, after edit(data_dir) has changed it."""
    with tempfile.TemporaryDirectory() as tmp:
        data = Path(tmp) / "data"
        shutil.copytree(PACK / "data", data)
        if edit:
            edit(data)
        env = dict(os.environ, RDI_LABS_DATA=str(data))
        out = subprocess.run([sys.executable, str(PACK / "labs.py"), lab], env=env,
                             capture_output=True, text=True, check=True)
        return out.stdout.splitlines()


def keep(name, predicate):
    def edit(data):
        path = data / (name + ".csv")
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            fields, rows = reader.fieldnames, [r for r in reader if predicate(r)]
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    return edit


def verdicts(lines):
    return [line for line in lines if line.isupper() or line.startswith(("RISK", "USE", "KEEP", "HOLD"))]


class SuppliedData(unittest.TestCase):
    def test_canary_supplied(self):
        self.assertEqual(verdicts(run("canary")), ["HOLD EXPOSURE", "ROLL BACK", "RECOVERED"])

    def test_deepfake_supplied(self):
        self.assertIn("RISK SIGNAL ONLY: route flagged calls to step-up checks", run("deepfake"))


class MissingEvidence(unittest.TestCase):
    def test_canary_without_spanish_rows_never_advances(self):
        lines = run("canary", keep("canary", lambda r: r["locale"] != "es"))
        self.assertNotIn("ELIGIBLE TO ADVANCE", lines)
        self.assertEqual(verdicts(lines), ["HOLD EXPOSURE", "HOLD EXPOSURE", "KEEP INCIDENT OPEN"])

    def test_canary_without_recovery_rows_keeps_incident_open(self):
        lines = run("canary", keep("canary", lambda r: r["window"] != "recovery"))
        self.assertNotIn("RECOVERED", lines)
        self.assertEqual(lines[-1], "KEEP INCIDENT OPEN")

    def test_canary_duplicate_row_holds(self):
        def duplicate(data):
            path = data / "canary.csv"
            text = path.read_text(encoding="utf-8")
            path.write_text(text + text.splitlines()[5] + chr(10), encoding="utf-8")
        self.assertEqual(verdicts(run("canary", duplicate))[1], "HOLD EXPOSURE")

    def test_canary_zero_denominator_holds(self):
        def zero(data):
            path = data / "canary.csv"
            path.write_text(path.read_text(encoding="utf-8").replace("decision,es,candidate,8,100",
                                                                      "decision,es,candidate,0,0"), encoding="utf-8")
        self.assertEqual(verdicts(run("canary", zero))[1], "HOLD EXPOSURE")

    def test_deepfake_header_only_is_not_sole_gate(self):
        lines = run("deepfake", keep("deepfake", lambda r: False))
        self.assertNotIn("USE AS SOLE GATE", lines)
        self.assertTrue(lines[0].startswith("INSUFFICIENT EVIDENCE"))

    def test_deepfake_familiar_generators_only_is_not_sole_gate(self):
        lines = run("deepfake", keep("deepfake", lambda r: r["group"] == "generator-seen-in-training"))
        self.assertNotIn("USE AS SOLE GATE", lines)
        self.assertTrue(lines[0].startswith("INSUFFICIENT EVIDENCE"))


if __name__ == "__main__":
    unittest.main()
