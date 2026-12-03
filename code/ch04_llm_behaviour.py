"""Companion code for Chapter 4, "How LLMs Behave".

Four small experiments on a real open model, SmolLM2-135M-Instruct (Apache-2.0, about 270 MB),
running on a laptop CPU. No API key and no GPU are needed.

  1. Tokens: how text is split, and why counts differ from words
  2. Next-token probabilities, and what temperature does to them
  3. Sampling: the same prompt, many runs, at different settings
  4. Context: a fact the model needs, kept or silently cut by a token budget

Setup (once):
    pip install torch --index-url https://download.pytorch.org/whl/cpu
    pip install transformers
Run:
    python ch04_llm_behaviour.py

Seeds are fixed, so on the same library versions and hardware you should get the same numbers.
Different versions or hardware can change individual outputs; the patterns should hold.
"""
from __future__ import annotations

import math
import re

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_ID = "HuggingFaceTB/SmolLM2-135M-Instruct"
torch.set_num_threads(4)
tok = AutoTokenizer.from_pretrained(MODEL_ID)
model = AutoModelForCausalLM.from_pretrained(MODEL_ID)
model.eval()


def chat_ids(user: str, system: str | None = None) -> torch.Tensor:
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": user}]
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    return tok(text, return_tensors="pt").input_ids


def generate(ids: torch.Tensor, temperature: float, top_p: float = 1.0, seed: int = 0, max_new: int = 40) -> str:
    torch.manual_seed(seed)
    kwargs = dict(max_new_tokens=max_new, pad_token_id=tok.eos_token_id)
    if temperature == 0:
        kwargs["do_sample"] = False
    else:
        kwargs.update(do_sample=True, temperature=temperature, top_p=top_p, top_k=0)
    with torch.no_grad():
        out = model.generate(ids, **kwargs)
    return tok.decode(out[0, ids.shape[1]:], skip_special_tokens=True).strip()


# --------------------------------------------------------------------------- 1. tokens
def part1() -> None:
    print("1. Tokens\n")
    samples = [
        "How long do I have to request a refund?",
        "Order #A7-99341-QX was refunded on 2026-11-03.",
        "Rückerstattung innerhalb von 30 Tagen",
        "refund refund refund refund",
        "Thanks! 👍",
    ]
    print(f"   {'text':48}{'chars':>6}{'words':>6}{'tokens':>7}")
    for s in samples:
        n = len(tok(s).input_ids)
        print(f"   {s:48}{len(s):>6}{len(s.split()):>6}{n:>7}")
    pieces = tok.convert_ids_to_tokens(tok("Order #A7-99341-QX").input_ids)
    print(f"\n   'Order #A7-99341-QX' is split into: {pieces}\n")


# --------------------------------------------------------------------------- 2. probabilities
def part2() -> None:
    print("2. Next-token probabilities, and what temperature does to them\n")
    ids = chat_ids("Complete the sentence with one word: The capital of France is")
    with torch.no_grad():
        logits = model(ids).logits[0, -1]
    top = torch.topk(logits, 5)
    words = [tok.decode([int(i)]) for i in top.indices]
    print(f"   {'token':>12}" + "".join(f"{'T=' + str(t):>9}" for t in (0.5, 1.0, 1.5)))
    probs = {t: torch.softmax(logits / t, dim=-1) for t in (0.5, 1.0, 1.5)}
    for w, i in zip(words, top.indices):
        print(f"   {w!r:>12}" + "".join(f"{float(probs[t][i]):>9.3f}" for t in (0.5, 1.0, 1.5)))
    for t in (0.5, 1.0, 1.5):
        p = probs[t]
        h = float(-(p * torch.log(p.clamp_min(1e-12))).sum())
        print(f"   T={t}: top token {float(p.max()):.1%}, entropy {h:.2f} nats")
    print()


# --------------------------------------------------------------------------- 3. sampling
def part3(runs: int = 20) -> None:
    print(f"3. Sampling: the same prompt, {runs} runs per setting\n")
    system = "You are a support assistant. Refunds are available within 30 days of purchase."
    ids = chat_ids("How many days do I have to ask for a refund? Answer in one sentence.", system)
    print(f"   {'setting':28}{'distinct answers':>17}{'mention 30':>12}")
    examples = {}
    for label, t, p in [("temperature 0 (greedy)", 0, 1.0), ("temperature 0.7, top-p 0.9", 0.7, 0.9),
                        ("temperature 1.0", 1.0, 1.0), ("temperature 1.5", 1.5, 1.0)]:
        outs = [generate(ids, t, p, seed=s) for s in range(runs)]
        ok = sum(bool(re.search(r"\b30\b|thirty", o, re.I)) for o in outs)
        print(f"   {label:28}{len(set(outs)):>17}{ok:>9}/{runs}")
        examples[label] = outs
    print(f"\n   The temperature-0 answer, every run: {examples['temperature 0 (greedy)'][0]!r}")
    print("\n   Two answers at temperature 1.5:")
    for o in examples["temperature 1.5"][:2]:
        print(f"     - {o[:110]}")
    print()


# --------------------------------------------------------------------------- 4. context
def part4() -> None:
    print("4. Context: a fact the model needs, kept or cut by a token budget\n")
    fact = "Policy note: refunds for sale items must be requested within 14 days."
    filler = ("Our store sells shoes, bags and accessories. Delivery usually takes three to five working days. "
              "Gift cards can be used online and in stores. ")
    question = "How many days do I have to request a refund for a sale item? Answer with the number."
    budget = 400                                   # tokens the application allows for documents

    def run(docs: str, keep: str) -> tuple[int, int, bool, str]:
        doc_ids = tok(docs).input_ids
        kept = doc_ids[-budget:] if keep == "last" else doc_ids[:budget]
        context = tok.decode(kept)
        ids = chat_ids(f"Documents:\n{context}\n\nQuestion: {question}")
        ans = generate(ids, 0, max_new=20)
        return len(doc_ids), len(kept), "14" in context, ans

    print(f"   {'fact placed':14}{'kept':>7}{'doc tokens':>12}{'sent':>6}{'fact sent':>11}  answer")
    for place in ("start", "end"):
        docs = (fact + " " + filler * 30) if place == "start" else (filler * 30 + fact)
        for keep in ("first", "last"):
            n, k, sent, ans = run(docs, keep)
            print(f"   {place:14}{keep:>7}{n:>12}{k:>6}{str(sent):>11}  {ans[:60]!r}")
    print()


if __name__ == "__main__":
    part1()
    part2()
    part3()
    part4()
