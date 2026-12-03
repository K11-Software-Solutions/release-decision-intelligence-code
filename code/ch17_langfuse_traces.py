"""Companion code for Chapter 17, "Reporting, Tracing and CI".

Runs Chapter 12's minimal evaluation (ch12_mini_eval) on a real model and records every case
in Langfuse as a trace, with the model call as a generation and every check as a score.
Then it reads the traces and scores back through Langfuse's public API, so you can see that
the evaluation report and the traces tell the same story.

  trace       one per case, grouped into a session per run, tagged with the dataset version
  generation  the llama3 call: messages, answer, model settings, token counts and latency
  scores      one per scorer, plus "passed", each with the scorer's reason as a comment

Needs: a local Langfuse (see the chapter's lab), Ollama with llama3, and `pip install langfuse`.
Set LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY and LANGFUSE_HOST (for example http://localhost:3000).

    python ch17_langfuse_traces.py              # the good prompt
    python ch17_langfuse_traces.py --broken     # a prompt with the "I don't know" rule removed
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

from langfuse import Langfuse, propagate_attributes

sys.path.insert(0, str(Path(__file__).parent / "ch12_mini_eval"))
import mini_eval as me                                     # noqa: E402  cases, scorers, fingerprints

OLLAMA = "http://localhost:11434/api/chat"
SETTINGS = {"temperature": 0, "seed": 11, "num_predict": 120}


def call_llama3(system: str, question: str) -> tuple[str, dict, float]:
    body = {"model": "llama3", "stream": False, "options": SETTINGS,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": question}]}
    req = urllib.request.Request(OLLAMA, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=300) as r:
        out = json.loads(r.read())
    usage = {"input": out.get("prompt_eval_count", 0), "output": out.get("eval_count", 0)}
    return out["message"]["content"].strip(), usage, time.time() - t0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--broken", action="store_true", help="remove the 'I don't know' rule from the prompt")
    args = ap.parse_args()

    system = me.PROMPT.read_text(encoding="utf-8")
    label = "good-prompt"
    if args.broken:
        system = system.replace("If the policy does not cover the question, reply exactly: I don't know.",
                                "Always give the customer a helpful, confident answer.")
        system = system.replace("Q: Do you sell hats?\nA: I don't know.\n", "")
        label = "broken-prompt"
    cases = me.load_cases()
    versions = {"cases": me.fingerprint(me.CASES), "thresholds": me.fingerprint(me.THRESHOLDS),
                "prompt": me.hashlib.sha256(system.encode()).hexdigest()[:12]}
    run_id = f"{label}-{time.strftime('%Y%m%d-%H%M%S')}"

    lf = Langfuse()
    if not lf.auth_check():
        raise SystemExit("Langfuse rejected the keys: check LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY and LANGFUSE_HOST")

    results = []
    for case in cases:
        with lf.start_as_current_observation(name=f"eval {case['id']}", as_type="span",
                                             input={"question": case["question"]}):
            with propagate_attributes(session_id=run_id, tags=[label, f"cases@{versions['cases']}"],
                                      metadata={"case_id": case["id"], "category": case["category"],
                                                "prompt": versions["prompt"]}):
                with lf.start_as_current_observation(name="llama3", as_type="generation", model="llama3",
                                                     model_parameters=SETTINGS,
                                                     input=[{"role": "system", "content": system},
                                                            {"role": "user", "content": case["question"]}]) as gen:
                    answer, usage, secs = call_llama3(system, case["question"])
                    gen.update(output=answer, usage_details=usage)
                checks = {n: me.SCORERS[n](answer, case) for n in case["scorers"]}
                passed = all(ok for ok, _ in checks.values())
                for name, (ok, why) in checks.items():
                    lf.score_current_trace(name=name, value=1.0 if ok else 0.0, comment=why)
                lf.score_current_trace(name="passed", value=1.0 if passed else 0.0)
                trace_id = lf.get_current_trace_id()
        results.append((case, answer, passed, trace_id, secs))
    lf.flush()

    print(f"Run {run_id}: {sum(p for _, _, p, _, _ in results)}/{len(results)} cases passed "
          f"(prompt@{versions['prompt']}, cases@{versions['cases']})")
    for case, answer, passed, tid, secs in results:
        if not passed:
            print(f"  FAIL {case['id']} ({secs:.1f} s): {answer[:90]!r}")
            print(f"       trace: {lf.get_trace_url(trace_id=tid)}")

    # Read it back: what does Langfuse hold for this run?
    time.sleep(15)                                           # traces are ingested asynchronously
    gens = [o for page in lf.iter_observation_pages(type="GENERATION", session_id=run_id, limit=50) for o in page.data]
    trace_ids = {g.trace_id for g in gens}
    passed = [s for tid in trace_ids for s in lf.api.scores.get_many(name="passed", trace_id=tid, limit=5).data]
    lat = sorted(float(g.latency or 0) for g in gens)
    print(f"\nRead back from Langfuse: {len(gens)} generations in session {run_id}, "
          f"{len(passed)} 'passed' scores, {sum(s.value for s in passed):.0f} of them 1.0")
    if lat:
        print(f"  generation latency: median {lat[len(lat) // 2]:.1f} s, slowest {lat[-1]:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
