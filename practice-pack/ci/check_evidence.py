"""Evaluate a normalised evidence file against a reviewed case manifest."""
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Example policy for one required check. Adjust the review window to the service.
OUTCOME = {
    "pass": "ship",
    "medium": "ship_with_conditions",
    "inconclusive": "needs_human",
    "high": "block",
    "critical": "block",
}
PRIORITY = ["ship", "ship_with_conditions", "needs_human", "block"]


def unique_fields(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError(f"duplicate JSON field: {name}")
        result[name] = value
    return result


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique_fields)


def evaluate(report, expected, env, now):
    if not isinstance(report, dict) or report.get("schema") != "rdi-example/1":
        raise ValueError("missing or unknown report schema")
    for field, key in (("sha", "GITHUB_SHA"), ("run", "GITHUB_RUN_ID"),
                       ("attempt", "GITHUB_RUN_ATTEMPT")):
        if not env.get(key) or report.get(field) != env[key]:
            raise ValueError(f"{field} does not match the current job")
    timestamp = datetime.fromisoformat(report["finished_at"].replace("Z", "+00:00"))
    if timestamp.utcoffset() is None or not timedelta(0) <= now - timestamp <= timedelta(hours=1):
        raise ValueError("invalid timestamp or evidence outside the one-hour window")
    if not isinstance(expected, list) or not expected or not all(
            isinstance(name, str) and name.strip() for name in expected):
        raise ValueError("invalid case manifest")
    if len(set(expected)) != len(expected):
        raise ValueError("duplicate case in manifest")
    cases = report["cases"]
    if not isinstance(cases, dict) or set(cases) != set(expected):
        raise ValueError("case IDs differ from the approved manifest")
    reasons = []
    verdict = "ship"
    for name, result in cases.items():
        if result not in OUTCOME:
            raise ValueError(f"unrecognised result for {name}")
        if result != "pass":
            reasons.append(f"{name}={result}")
        verdict = max((verdict, OUTCOME[result]), key=PRIORITY.index)
    return verdict, (", ".join(reasons) if reasons else f"{len(cases)} required cases passed")


def main(args):
    if len(args) != 2:
        print("Usage: python check_evidence.py evidence.json expected.json", file=sys.stderr)
        return 2
    try:
        verdict, reason = evaluate(load(args[0]), load(args[1]), os.environ, datetime.now(timezone.utc))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as problem:
        verdict, reason = "block", str(problem)
    print(f"{verdict}: {reason}")
    return 0 if verdict == "ship" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
