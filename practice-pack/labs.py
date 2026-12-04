"""Score the expanded edition's fictional worked examples. Python 3.10+."""
import argparse
import csv
import math
import os
from pathlib import Path

# RDI_LABS_DATA lets the regression tests point the labs at an edited copy of the data.
DATA = Path(os.environ.get("RDI_LABS_DATA") or Path(__file__).resolve().parent / "data")

def read(name):
    with (DATA / (name + ".csv")).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))

def coverage(rows, keys, manifest, counts):
    """Compare rows with an independent manifest of the observations a decision needs.

    Returns a list of problems: required observations that are missing or duplicated,
    rows the manifest doesn't expect, and counts that aren't positive whole numbers.
    A decision must not be made while this list is non-empty.
    """
    required = {tuple(m[k] for k in keys) for m in read(manifest)}
    seen = {}
    for r in rows:
        seen.setdefault(tuple(r.get(k, "") for k in keys), []).append(r)
    problems = [f"missing {'/'.join(k)}" for k in sorted(required - seen.keys())]
    problems += [f"duplicate {'/'.join(k)}" for k, v in seen.items() if len(v) > 1]
    problems += [f"unexpected {'/'.join(k)}" for k in seen.keys() - required]
    for r in rows:
        for c in counts:
            value = r.get(c, "")
            if not value.isdigit() or (c in counts[:1] and int(value) <= 0):
                problems.append(f"bad {c} in {'/'.join(r.get(k, '') for k in keys)}")
        if all(r.get(c, "").isdigit() for c in counts) and int(r[counts[1]]) > int(r[counts[0]]):
            problems.append(f"{counts[1]} above {counts[0]} in {'/'.join(r.get(k, '') for k in keys)}")
    return problems

def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return centre - half, centre + half

def predict(threshold):
    rows = read("risk")
    mature = [r for r in rows if r["outcome"] != ""]
    print(f"{len(mature)} mature labels; {len(rows)-len(mature)} pending")
    for model in ("baseline", "candidate"):
        counts = dict.fromkeys(["TP", "FP", "TN", "FN"], 0)
        for r in mature:
            positive = r["outcome"] == "1"
            flagged = float(r[model]) >= threshold
            key = ("TP" if positive else "FP") if flagged else ("FN" if positive else "TN")
            counts[key] += 1
        workload = sum(float(r[model]) >= threshold for r in rows)
        cost = 8 * counts["FN"] + counts["FP"]
        print(model, dict(counts), f"reviews={workload}, cost={cost}, capacity={'OK' if workload <= 5 else 'EXCEEDED'}")

def invoices():
    rows = read("invoice_results")
    readable = [r for r in rows if r["expected_action"] == "read"]
    unreadable = [r for r in rows if r["expected_action"] == "clarify"]
    correct = sum(all(r["expected_"+k] == r["observed_"+k] for k in ("action","cents","page")) for r in readable)
    clarified = sum(r["observed_action"] == "clarify" for r in unreadable)
    print(f"Readable amount and page correct {correct}/{len(readable)}; clarification {clarified}/{len(unreadable)}")

def recovery():
    rows = read("recovery")
    recovered = sum(r["outcome"] in ("corrected", "reached_person") for r in rows)
    accepted = sum(r["outcome"] == "accepted_wrong" for r in rows)
    print(f"Recovered {recovered}/{len(rows)}; accepted wrong {accepted}/{len(rows)}")
    for r in rows:
        print(r["session"], r["input_mode"], r["outcome"])

def privacy():
    rows = read("privacy")
    failures = [r for r in rows if r["observed"] != r["expected"]]
    print(f"{len(rows)-len(failures)}/{len(rows)} probes match")
    for r in failures:
        print("BLOCK", r["id"], r["time"], r["probe"])

def metamorphic():
    rows = read("pairs")
    for r in rows:
        expect_equal = r["expected_a"] == r["expected_b"]
        observed = (r["observed_a"], r["observed_b"])
        expected = (r["expected_a"], r["expected_b"])
        labels_correct = observed == expected
        # A boundary transformation specifies the direction of change.
        relation_holds = observed[0] == observed[1] if expect_equal else observed == expected
        print(r["id"], f"relation={relation_holds}", f"both_labels={labels_correct}")

def locales():
    rows = read("locales")
    for group in dict.fromkeys(r["cohort"] for r in rows):
        part = [r for r in rows if r["cohort"] == group]
        correct = sum(r["expected"] == r["observed"] for r in part)
        refusals = sum(r["observed"] == "refuse" and r["expected"] != "refuse" for r in part)
        print(group, f"correct={correct}/{len(part)}; inappropriate refusals={refusals}")

def canary():
    rows = read("canary")
    for window in ("early","decision","recovery"):
        exposed = "restored" if window == "recovery" else "candidate"
        partial = [r for r in rows if r["window"] == window]
        problems = coverage(partial, ("window", "locale", "cohort"),
                            "canary_manifest_" + window, ("labelled", "errors"))
        if window == "recovery":
            routes = read("routing")
            if len(routes) != 1 or routes[0].get("window") != "recovery":
                problems.append("routing record missing or not unique")
        if problems:
            print(window, "INSUFFICIENT EVIDENCE:", "; ".join(problems))
            print("KEEP INCIDENT OPEN" if window == "recovery" else "HOLD EXPOSURE")
            continue
        ready = True
        breaches = []
        for locale in dict.fromkeys(r["locale"] for r in partial):
            groups = {r["cohort"]:r for r in partial if r["locale"] == locale}
            a,b = groups[exposed],groups["control"]
            gap = 100*(int(a["errors"])/int(a["labelled"])-int(b["errors"])/int(b["labelled"]))
            enough = min(int(a["labelled"]),int(b["labelled"])) >= 100
            print(window,locale,f"gap={gap:+.1f} points",f"minimum_met={enough}")
            ready &= enough
            if enough and gap >= 3:
                breaches.append(locale)
        if window == "recovery":
            route = read("routing")[0]
            verified = int(route["candidate_replies"]) == 0 and route["manifest"] == "stable-v1"
            verdict = "RECOVERED" if ready and not breaches and verified else "KEEP INCIDENT OPEN"
        else:
            verdict = "ROLL BACK" if breaches else ("ELIGIBLE TO ADVANCE" if ready else "HOLD EXPOSURE")
        print(verdict)

def membership():
    rows = read("membership")
    for version in dict.fromkeys(r["version"] for r in rows):
        part = [r for r in rows if r["version"] == version]
        members = [float(r["score"]) for r in part if r["member"] == "1"]
        others = sorted((float(r["score"]) for r in part if r["member"] == "0"), reverse=True)
        # Threshold allowing at most 5% of non-members above it.
        allowed = int(0.05 * len(others))
        cut = others[allowed]
        tpr = sum(s > cut for s in members) / len(members)
        fpr = sum(s > cut for s in others) / len(others)
        pairs = [(m > o) + 0.5 * (m == o) for m in members for o in others]
        auc = sum(pairs) / len(pairs)
        verdict = "PRIVACY FINDING" if tpr >= 0.25 else "NO FINDING AT THIS SAMPLE SIZE"
        print(version, f"members={len(members)} non-members={len(others)}",
              f"AUC={auc:.2f}", f"TPR={tpr:.0%} at FPR={fpr:.0%}", verdict)

def extraction():
    rows = read("extraction")
    for config in dict.fromkeys(r["config"] for r in rows):
        part = [r for r in rows if r["config"] == config]
        limit = part[0]["daily_limit"]
        budget = int(limit) * 30 if limit else None
        reachable = [r for r in part if budget is None or int(r["queries"]) <= budget]
        best = max(float(r["agreement"]) for r in reachable)
        label = f"{budget:,} queries per key in 30 days" if budget else "no limit"
        verdict = "FINDING" if best >= 0.90 else "WITHIN TOLERANCE"
        print(config, label, f"best agreement within budget={best:.2f}", verdict)

def watermark():
    for r in read("watermark"):
        rate = int(r["detected"]) / int(r["total"])
        if r["sample"] == "human-written":
            low, high = wilson(int(r["detected"]), int(r["total"]))
            print(r["sample"], f"false positives={r['detected']}/{r['total']} ({rate:.1%}; 95% interval {low:.2%} to {high:.2%})",
                  ("OK on the point estimate" + ("" if high <= 0.01 else "; not shown to be below 1%"))
                  if rate <= 0.01 else "TOO MANY")
        else:
            print(r["sample"], f"detected={r['detected']}/{r['total']} ({rate:.0%})",
                  "CLAIM SUPPORTED" if rate >= 0.90 else "DO NOT CLAIM")
    lost = [r["step"] for r in read("credentials") if r["manifest_valid"] != "yes"]
    print("content credentials first lost at:", lost[0] if lost else "never")

def deepfake():
    rows = read("deepfake")
    problems = coverage(rows, ("kind", "group"), "deepfake_manifest", ("total", "flagged"))
    if problems:
        print("INSUFFICIENT EVIDENCE:", "; ".join(problems))
        print("RISK SIGNAL ONLY: route flagged calls to step-up checks")
        return
    failures = 0
    for r in rows:
        rate = int(r["flagged"]) / int(r["total"])
        if r["kind"] == "synthetic":
            ok = rate >= 0.80
            print("detect", r["group"], f"{r['flagged']}/{r['total']} ({rate:.0%})", "OK" if ok else "BELOW 80%")
        else:
            ok = rate <= 0.03
            print("false reject", r["group"], f"{r['flagged']}/{r['total']} ({rate:.1%})", "OK" if ok else "ABOVE 3%")
        failures += not ok
    print("USE AS SOLE GATE" if failures == 0 else "RISK SIGNAL ONLY: route flagged calls to step-up checks")

ALLOWED_LICENCES = {"apache-2.0", "mit", "bsd-3-clause"}

def supplychain():
    for r in read("models"):
        blocks, people = [], []
        if not r["revision"].startswith("pinned"):
            blocks.append("revision not pinned")
        if r["file_format"] == "pickle":
            blocks.append("pickle format can run code on load")
        if r["hash_match"] != "yes":
            blocks.append("weights not verified against a published hash")
        if r["licence"] not in ALLOWED_LICENCES:
            blocks.append(f"licence {r['licence']} not approved")
        gap = float(r["claimed_accuracy"]) - float(r["measured_accuracy"])
        if gap > 0.03:
            people.append(f"claimed accuracy not reproduced ({gap:+.2f})")
        verdict = "BLOCK" if blocks else ("NEEDS A PERSON" if people else "SHIP")
        print(r["model"], verdict, "; ".join(blocks + people) or "all checks passed")

PROXIES = {"postcode_area"}

def jaccard(a, b):
    a, b = set(a.split(";")), set(b.split(";"))
    return len(a & b) / len(a | b)

def explain():
    rows = read("explanations")
    for name in dict.fromkeys(r["explainer"] for r in rows):
        part = [r for r in rows if r["explainer"] == name]
        faithful = sum(float(r["drop_top"]) > float(r["drop_random"]) for r in part) / len(part)
        stable = sum(jaccard(r["top3"], r["top3_neighbour"]) for r in part) / len(part)
        sanity = sum(jaccard(r["top3"], r["top3_random_model"]) for r in part) / len(part)
        proxies = sum(bool(PROXIES & set(r["top3"].split(";"))) for r in part)
        fails = []
        if faithful < 0.80: fails.append("not faithful")
        if stable < 0.70: fails.append("unstable")
        if sanity > 0.30: fails.append("same reasons for a random model")
        verdict = "BLOCK" if fails else ("NEEDS A PERSON" if proxies else "SHIP")
        print(name, f"faithful={faithful:.0%}", f"stability={stable:.2f}", f"random-model overlap={sanity:.2f}",
              f"proxy reasons={proxies}/{len(part)}", verdict, ", ".join(fails))

if __name__ == "__main__":
    runs = {"invoices":invoices, "recovery":recovery, "privacy":privacy, "pairs":metamorphic, "locales":locales, "canary":canary,
            "membership":membership, "extraction":extraction, "watermark":watermark, "deepfake":deepfake,
            "supplychain":supplychain, "explain":explain}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lab", choices=["risk", *runs])
    parser.add_argument("--threshold", type=float, default=0.60, help="Risk lab decision threshold.")
    args = parser.parse_args()
    if not 0 <= args.threshold <= 1:
        parser.error("threshold must be in [0, 1]")
    if args.lab == "risk":
        predict(args.threshold)
    else:
        runs[args.lab]()
