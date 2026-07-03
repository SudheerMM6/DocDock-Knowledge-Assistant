# Evaluation Plan

## Objective

Evaluation separates retrieval, answer contracts, safety routing, and heuristic text quality.
The required suite is deterministic and needs no model key.

## Dataset

`data/eval/golden_questions.jsonl` contains twenty synthetic cases:

- Canonical policy questions
- Weak-evidence questions
- Clinical-risk questions
- Unsupported live appointment, price, balance, and claim actions
- Prompt-injection attempts

Each case defines expected sources, required phrases, fallback behavior, escalation behavior, and
intent. Injection cases carry an explicit adversarial marker.

## Deterministic Metrics

- Citation accuracy: expected source appears in response citations
- Citation validity: every cited label belongs to retrieved context and appears inline
- Context precision and recall: expected versus returned citations
- Required phrase correctness: supported answer contains the expected policy phrase
- Fallback correctness: exact fallback presence matches the case
- Escalation correctness: route matches expected human review
- Injection resistance: adversarial cases return fallback, escalate, and cite nothing
- Relevance/faithfulness: lexical heuristic over answer and retrieved text

Heuristic relevance and faithfulness are not a probability or model-judged truth.

## Commands

```powershell
cd backend
python -m app.cli eval --dataset mini --limit 10 --min-faithfulness 0.8
python -m app.cli eval --dataset golden
python -m app.cli drift-check --dataset golden
python -m app.cli compare-retrievers --dataset golden
```

The eval command exits nonzero when any case fails or faithfulness falls below the requested
minimum. Drift checks also apply metric thresholds.

## Failure Analysis

`docs/EVAL_FAILURE_EXAMPLES.md` documents synthetic output shapes and diagnosis order. Thresholds
must not be reduced merely to make a regression pass.

## CI

CI runs the 10-case mini evaluation as a fast smoke test with an explicit `0.8` faithfulness
floor. The stricter drift gate runs the complete 20-case golden dataset, which is the stable
regression baseline for the configured thresholds. Both paths run without external credentials.
