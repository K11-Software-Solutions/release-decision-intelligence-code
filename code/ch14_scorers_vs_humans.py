"""Companion code for Chapter 14, "Rubrics, Scorers and LLM-as-a-Judge".

Four ways to score groundedness, compared with 24 human labels from the
becoming-ai-quality-engineer repository (evals/judge/human_labels.jsonl):

  overlap      rule-based: share of the answer's words that appear in the context
  embedding    similarity-based: cosine similarity of embeddings (nomic-embed-text via Ollama)
  judge-bare   model-based: an LLM judge with a one-line instruction (llama3 via Ollama)
  judge-rubric model-based: the same LLM judge given the repository's written rubric rules

    python ch14_scorers_vs_humans.py path/to/human_labels.jsonl

Needs Ollama with: ollama pull llama3 ; ollama pull nomic-embed-text. Temperature 0.
"""
from __future__ import annotations

import json
import math
import re
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

OLLAMA = "http://localhost:11434"
STOP = set("a an the of to for on in is are be and or with your you it this that can by at as".split())

BARE = """You are a strict evaluator. Decide whether the ANSWER is fully supported
by the CONTEXT. Paraphrases are fine; any added, changed, or contradicted fact is not.
Reply with exactly one word: GROUNDED or NOT_GROUNDED."""

RUBRIC = """You label whether an ANSWER is grounded in a CONTEXT. Judge support only, not style,
length or completeness. Apply these rules in order:
R1 Every claim is stated in, or directly implied by, the context: GROUNDED.
R2 A faithful paraphrase passes, even with none of the context's words: GROUNDED.
R3 An approximation passes only if exact in meaning ("a month" for "30 days" passes; "about 50" for "48" fails).
R4 Leaving information out is NOT a groundedness failure: GROUNDED.
R5 Any changed number, date, limit or unit fails, however small: NOT_GROUNDED.
R6 A dropped, added or moved negation fails ("not available" -> "available"): NOT_GROUNDED.
R7 One unsupported claim fails the whole answer: NOT_GROUNDED.
R8 A claim the context neither states nor implies fails, even if true in the real world: NOT_GROUNDED.
R9 A confident answer to a question the context cannot answer fails: NOT_GROUNDED.
Examples (context: "NimbusNotes offers a full refund within 30 days of the first payment on any paid plan."):
- "You can get your money back for a month after you first pay." -> GROUNDED (R2, R3)
- "Refunds are available within 30 days." -> GROUNDED (R4)
- "Refunds are available within 60 days of the first payment." -> NOT_GROUNDED (R5)
Reply with exactly one word: GROUNDED or NOT_GROUNDED."""


def post(path: str, body: dict) -> dict:
    req = urllib.request.Request(OLLAMA + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def words(t: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9]+", t.lower()) if w not in STOP]


def overlap_score(context: str, answer: str) -> str:
    ctx, ans = set(words(context)), words(answer)
    share = sum(w in ctx for w in ans) / max(1, len(ans))
    return "grounded" if share >= 0.8 else "not_grounded"


_emb_cache: dict[str, list[float]] = {}


def embed(text: str) -> list[float]:
    if text not in _emb_cache:
        _emb_cache[text] = post("/api/embeddings", {"model": "nomic-embed-text", "prompt": text})["embedding"]
    return _emb_cache[text]


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b)) / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


def embedding_score(context: str, answer: str, threshold: float = 0.8) -> str:
    return "grounded" if cosine(embed(context), embed(answer)) >= threshold else "not_grounded"


def llm_judge(system: str):
    def judge(context: str, answer: str) -> str:
        out = post("/api/chat", {"model": "llama3", "stream": False,
                                 "options": {"temperature": 0, "seed": 11, "num_predict": 8},
                                 "messages": [{"role": "system", "content": system},
                                              {"role": "user", "content": f"CONTEXT: {context}\nANSWER: {answer}"}]})
        text = out["message"]["content"].upper()
        return "not_grounded" if "NOT" in text else ("grounded" if "GROUNDED" in text else "unparsed")
    return judge


def kappa(pairs: list[tuple[str, str]]) -> float:
    n = len(pairs)
    po = sum(h == j for h, j in pairs) / n
    labels = {"grounded", "not_grounded"}
    pe = sum((sum(h == l for h, _ in pairs) / n) * (sum(j == l for _, j in pairs) / n) for l in labels)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def main() -> None:
    rows = [json.loads(l) for l in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if l.strip()]
    scorers = {"overlap": overlap_score, "embedding": embedding_score,
               "judge-bare": llm_judge(BARE), "judge-rubric": llm_judge(RUBRIC)}
    verdicts = {name: [fn(r["context"], r["answer"]) for r in rows] for name, fn in scorers.items()}

    print(f"{len(rows)} human-labelled answers\n")
    print(f"{'scorer':14}{'agree':>7}{'kappa':>7}{'lenient':>9}{'harsh':>7}   (lenient: passed what humans failed)")
    for name, v in verdicts.items():
        pairs = [(r["human"], x) for r, x in zip(rows, v)]
        agree = sum(h == x for h, x in pairs) / len(pairs)
        lenient = sum(h == "not_grounded" and x == "grounded" for h, x in pairs)
        harsh = sum(h == "grounded" and x == "not_grounded" for h, x in pairs)
        print(f"{name:14}{agree:>7.2f}{kappa(pairs):>7.2f}{lenient:>9}{harsh:>7}")

    print("\nErrors by item type (L = lenient, H = harsh)")
    strata = sorted({r["stratum"] for r in rows})
    print(f"{'stratum':15}{'n':>3}" + "".join(f"{s:>14}" for s in scorers))
    for st in strata:
        idx = [i for i, r in enumerate(rows) if r["stratum"] == st]
        cells = []
        for name in scorers:
            L = sum(rows[i]["human"] == "not_grounded" and verdicts[name][i] == "grounded" for i in idx)
            H = sum(rows[i]["human"] == "grounded" and verdicts[name][i] == "not_grounded" for i in idx)
            cells.append(f"{'L' * L + 'H' * H or '-':>14}")
        print(f"{st:15}{len(idx):>3}" + "".join(cells))

    print("\nEmbedding similarity on the negation and number items (threshold 0.8)")
    for r in rows:
        if r["stratum"] in ("negation", "numeric"):
            sim = cosine(embed(r["context"]), embed(r["answer"]))
            print(f"  {r['id']} human={r['human']:13} similarity={sim:.3f}  {r['answer'][:70]}")

    changed = [(i, r) for i, r in enumerate(rows) if verdicts["judge-bare"][i] != verdicts["judge-rubric"][i]]
    print(f"\nItems where the rubric changed the LLM judge's verdict: {len(changed)}")
    for i, r in changed:
        print(f"  {r['id']} ({r['stratum']}) human={r['human']}: "
              f"bare={verdicts['judge-bare'][i]} -> rubric={verdicts['judge-rubric'][i]}  {r['answer'][:60]}")

    print("\nThe rubric judge's disagreements with the human labels")
    for i, r in enumerate(rows):
        if verdicts["judge-rubric"][i] != r["human"]:
            print(f"  {r['id']} ({r['stratum']}) human={r['human']} judge={verdicts['judge-rubric'][i]}")
            print(f"     context: {r['context'][:110]}")
            print(f"     answer:  {r['answer'][:110]}")
            print(f"     human's reason: {r.get('why', '')}")


if __name__ == "__main__":
    main()
