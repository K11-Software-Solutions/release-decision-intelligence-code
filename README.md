# Release Decision Intelligence for AI Systems: companion code

This repository holds the companion code for the book *Release Decision Intelligence for AI Systems: Testing, Evaluation, and Quality Gates for LLMs, RAG, and Agents* by Kavita Jadhav. It is for readers working through the book's labs: QA engineers, SDETs and AI engineers who want to run each experiment and see the numbers for themselves.

The book's main labs live in their own repositories, named in each chapter and in Appendix A. This repository holds the two things that belong to the book itself:

| Folder | What it contains | Book |
|---|---|---|
| `code/` | The companion scripts for Chapters 4, 5, 12, 13, 14, 16, 17, 25, 28 and 29, each with the output recorded for the book | "Companion code" at the end of each of those chapters |
| `practice-pack/` | The expanded-edition practice pack for Part X (Chapters 30 to 37) and Part XI (Chapters 38 and 39), with the CI examples for Chapters 2 and 18 | Appendix A, "Expanded-edition practice pack" |

The book prints the companion scripts in Appendix G, and the PDF carries the practice pack as an attachment. This repository lets you run them without retyping, and it receives fixes.

## Getting started

```bash
gh repo clone K11-Software-Solutions/release-decision-intelligence-code
cd release-decision-intelligence-code
python code/ch25_uncertainty.py
```

Python 3.10 or later is enough for every script that needs only the standard library. Compare what you see with `code/ch25_output.txt`.

## The companion scripts

| Chapter | Script | Needs | Run |
|---|---|---|---|
| 4 | `ch04_llm_behaviour.py` | `torch` (CPU wheel) and `transformers`; downloads SmolLM2-135M once (~270 MB) | `python code/ch04_llm_behaviour.py` |
| 5 | `ch05_prompt_regression.py` | Ollama with `llama3`, or `--backend hf` for SmolLM2 on the CPU | `python code/ch05_prompt_regression.py [--backend ollama\|hf] [--model NAME]` |
| 12 | `ch12_mini_eval/` | Standard library; Ollama only for `--system ollama` | `cd code/ch12_mini_eval && python mini_eval.py [--system fake\|broken\|ollama]` |
| 13 | `ch13_dataset_check.py`, `ch13_new_cases.jsonl` | Standard library; a dataset and docs folder from `becoming-ai-quality-engineer` | `python code/ch13_dataset_check.py DATASET.jsonl --docs DOCS_DIR` |
| 14 | `ch14_scorers_vs_humans.py` | `evals/judge/human_labels.jsonl` from `becoming-ai-quality-engineer`; Ollama with `llama3` and `nomic-embed-text` | `python code/ch14_scorers_vs_humans.py path/to/human_labels.jsonl` |
| 16 | `ch16_faithfulness_tools.py` | The same labels file; RAGAS and DeepEval, as set up in Chapter 16 | `python code/ch16_faithfulness_tools.py path/to/human_labels.jsonl [--penalize-ambiguous]` |
| 17 | `ch17_langfuse_traces.py` | A local Langfuse, Ollama with `llama3`, `pip install langfuse`; reuses `ch12_mini_eval/` | `python code/ch17_langfuse_traces.py [--broken]` |
| 25 | `ch25_uncertainty.py` | Standard library | `python code/ch25_uncertainty.py` |
| 28 | `ch28_decision_metrics.py` | Standard library; decision records from `k11techlab-release-gate-mcp` | `python code/ch28_decision_metrics.py DECISION_DIR [--team-calls calls.csv]` |
| 29 | `ch29_portfolio_check.py` | Standard library | `python code/ch29_portfolio_check.py PATH_TO_A_REPOSITORY` |

Each script's opening comment explains what it does and how to read the results. The `chNN_output.txt` files hold the output recorded for the book. Results from real models can differ with model, library version and hardware; the patterns described in the chapter should hold.

## The practice pack

```bash
cd practice-pack
python labs.py canary
python robotics_lab.py
```

`practice-pack/README.txt` lists every exercise. All data in the pack is fictional teaching material, and none of it needs a model, a network connection or an API key.

## Checks

The workflow in `.github/workflows/check.yml` runs every standard-library script and exercise on each push, so a broken script is visible before a reader finds it.

## Licence

The code is released under the MIT Licence; see `LICENSE`. The book text is not covered by this licence.

## Citing

Jadhav, K. (2026). *Release Decision Intelligence for AI Systems: Testing, Evaluation, and Quality Gates for LLMs, RAG, and Agents.* K11 Software Solutions.
