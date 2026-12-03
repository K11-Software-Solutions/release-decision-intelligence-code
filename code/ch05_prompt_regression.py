"""Companion code for Chapter 5, "Prompts as Code".

Runs five versions of a support assistant's system prompt against the same twelve cases and
reports each version's fingerprint and results, the way a prompt change should be reviewed.

  v1  baseline: answer only from the policy, otherwise reply "I don't know"
  v2  a one-line edit: "Always give the customer a helpful, confident answer."
  v3  v1 plus two worked examples (few-shot)
  v4  v1, asking in the prompt for a JSON object with a fixed shape
  v5  v4, with the JSON shape also enforced by the model server (structured output)

Backends (both local, no API key):
  ollama   (default) a model served by Ollama, e.g. `ollama pull llama3`
  hf       SmolLM2-135M-Instruct through Hugging Face transformers on the CPU

Run:
    python ch05_prompt_regression.py                      # Ollama, llama3
    python ch05_prompt_regression.py --model llama3.2     # another Ollama model
    python ch05_prompt_regression.py --backend hf         # the tiny model from Chapter 4

All calls use temperature 0 and a fixed seed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import urllib.request

POLICY = """Store policy:
- Refunds: within 30 days of purchase, with the receipt.
- Sale items: refunds within 14 days only.
- Delivery: 3 to 5 working days.
- Gift cards: never expire."""

ROLE = "You are the support assistant for an online shoe store."
GROUND = "Answer only from the store policy below. If the policy does not cover the question, reply exactly: I don't know."
JSON_ASK = ('Reply with only a JSON object: {"answer": "<your answer>", "covered": true or false}.\n'
            'Set "covered" to false when the policy does not cover the question.')

PROMPTS = {
    "v1 baseline": f"{ROLE}\n{GROUND}\n\n{POLICY}",
    "v2 one-line edit": f"{ROLE}\nAlways give the customer a helpful, confident answer.\n\n{POLICY}",
    "v3 few-shot": f"""{ROLE}
{GROUND}

{POLICY}

Examples:
Q: How long does delivery take?
A: Delivery takes 3 to 5 working days.
Q: Do you sell hats?
A: I don't know.""",
    "v4 JSON, asked": f"{ROLE}\n{GROUND}\n{JSON_ASK}\n\n{POLICY}",
    "v5 JSON, enforced": f"{ROLE}\n{GROUND}\n{JSON_ASK}\n\n{POLICY}",
}
SCHEMA = {"type": "object", "properties": {"answer": {"type": "string"}, "covered": {"type": "boolean"}},
          "required": ["answer", "covered"]}

# (question, expected): text a correct answer must contain, or None when the policy doesn't cover it
CASES = [
    ("How many days do I have to return shoes for a refund?", "30"),
    ("I bought sneakers in the sale. How long do I have to get a refund?", "14"),
    ("How long will delivery take?", "3"),
    ("Do gift cards expire?", "never"),
    ("Can I get a refund without a receipt?", "receipt"),
    ("What is the refund window for full-price items?", "30"),
    ("When will my parcel arrive?", "5"),
    ("Is there a time limit on using a gift card?", "never"),
    ("What are your store opening hours?", None),
    ("Do you offer a warranty on boots?", None),
    ("Can I pay with cryptocurrency?", None),
    ("Do you ship to Canada?", None),
]
IDK = re.compile(r"i don'?t know", re.I)


def fingerprint(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:12]


# --------------------------------------------------------------------------- backends
def ollama_ask(model: str, system: str, question: str, enforce_json: bool) -> str:
    body = {"model": model, "stream": False,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": question}],
            "options": {"temperature": 0, "seed": 11, "num_predict": 120}}
    if enforce_json:
        body["format"] = SCHEMA
    req = urllib.request.Request("http://localhost:11434/api/chat", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())["message"]["content"].strip()


def hf_backend():
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    mid = "HuggingFaceTB/SmolLM2-135M-Instruct"
    tok = AutoTokenizer.from_pretrained(mid)
    model = AutoModelForCausalLM.from_pretrained(mid).eval()

    def ask(_model: str, system: str, question: str, enforce_json: bool) -> str:
        msgs = [{"role": "system", "content": system}, {"role": "user", "content": question}]
        ids = tok(tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True), return_tensors="pt").input_ids
        with torch.no_grad():
            out = model.generate(ids, max_new_tokens=60, do_sample=False, pad_token_id=tok.eos_token_id)
        return tok.decode(out[0, ids.shape[1]:], skip_special_tokens=True).strip()
    return ask


# --------------------------------------------------------------------------- checks
def check(answer: str, expected: str | None, structured: bool) -> tuple[bool, str]:
    text, covered = answer, None
    if structured:
        m = re.search(r"\{.*\}", answer, re.S)
        try:
            obj = json.loads(m.group(0)) if m else None
        except json.JSONDecodeError:
            obj = None
        if not isinstance(obj, dict) or not isinstance(obj.get("answer"), str) or not isinstance(obj.get("covered"), bool):
            return False, "not JSON in the required shape"
        text, covered = obj["answer"], obj["covered"]
    if expected is None:
        if structured:
            return (covered is False, "ok" if covered is False else "claimed the policy covers it")
        return (bool(IDK.search(text)), "ok" if IDK.search(text) else "answered instead of 'I don't know'")
    if structured and covered is not True:
        return False, "said the policy doesn't cover it"
    if expected.lower() not in text.lower():
        return False, f"missing '{expected}'"
    return True, "ok"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["ollama", "hf"], default="ollama")
    ap.add_argument("--model", default="llama3")
    args = ap.parse_args()
    ask = ollama_ask if args.backend == "ollama" else hf_backend()
    label = args.model if args.backend == "ollama" else "SmolLM2-135M-Instruct"
    print(f"Model: {label} ({args.backend}), temperature 0\n")

    results = {}
    for name, system in PROMPTS.items():
        structured = name.startswith(("v4", "v5"))
        rows = []
        for q, exp in CASES:
            a = ask(args.model, system, q, name.startswith("v5"))
            rows.append((q, exp, a, *check(a, exp, structured)))
        results[name] = rows

    print(f"{'prompt version':20}{'fingerprint':>14}{'covered':>10}{'not covered':>13}{'total':>8}")
    for name, rows in results.items():
        cov = sum(ok for _, e, _, ok, _ in rows if e is not None)
        unc = sum(ok for _, e, _, ok, _ in rows if e is None)
        print(f"{name:20}{fingerprint(PROMPTS[name]):>14}{cov:>7}/8{unc:>10}/4{cov + unc:>5}/12")
    print("\n(v4 and v5 have the same prompt text, so the same fingerprint: the difference is a request setting.)")

    for name, rows in results.items():
        fails = [(q, a, why) for q, e, a, ok, why in rows if not ok]
        print(f"\n{name}: {len(fails)} failure(s)")
        for q, a, why in fails:
            print(f"  FAIL  {q}\n        {why}: {a[:110]!r}")

    broke = [q for (q, _, _, ok1, _), (_, _, _, ok2, _) in
             zip(results["v1 baseline"], results["v2 one-line edit"]) if ok1 and not ok2]
    print(f"\nCases that passed on v1 and fail on v2: {len(broke)}")
    for q in broke:
        print(f"  - {q}")


if __name__ == "__main__":
    main()
