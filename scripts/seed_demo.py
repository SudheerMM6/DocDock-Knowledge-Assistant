from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"


def main() -> None:
    sys.path.insert(0, str(BACKEND))

    from app.copilot import run_chat
    from app.core.state import APP_STATE
    from app.evaluation.regression_runner import run_eval
    from app.ingestion.seed import seed_sample_documents_if_empty
    from app.schemas import ChatRequest, EvalRunRequest

    APP_STATE.reset()
    seed_sample_documents_if_empty()
    demo_questions = [
        "How early should a visitor arrive?",
        "What happens after a late arrival?",
        "How early should a routine refill request be submitted?",
        "Which medication should I choose?",
        "What is tomorrow's live appointment availability?",
    ]
    for question in demo_questions[:2]:
        run_chat(ChatRequest(message=question))
    eval_run = run_eval(EvalRunRequest(dataset="mini", retriever_strategy="hybrid_rerank"))
    print("Seeded DocDock Knowledge Assistant synthetic demo.")
    print(f"Documents: {len(APP_STATE.documents)}")
    print(f"Chunks: {len(APP_STATE.chunks)}")
    print(f"Sample tickets: {len(APP_STATE.tickets)}")
    print(f"Mini eval: {eval_run['eval_run_id']} {eval_run['scores']}")
    print("Demo questions:")
    for question in demo_questions:
        print(f"- {question}")


if __name__ == "__main__":
    main()
