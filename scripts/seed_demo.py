from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
sys.path.insert(0, str(BACKEND))

from app.core.state import APP_STATE
from app.evaluation.regression_runner import run_eval
from app.ingestion.loaders import load_text_file
from app.ingestion.indexing import index_document
from app.schemas import ChatRequest, EvalRunRequest, SourceMetadata
from app.copilot import run_chat


def seed_documents() -> None:
    metadata = SourceMetadata(
        source_owner="support-ops",
        source_type="policy",
        version="v1",
        effective_date="2026-01-01",
        is_canonical=True,
        last_reviewed_at="2026-06-18",
    )
    for path in sorted((ROOT / "data" / "support_docs").glob("*.md")):
        _title, text = load_text_file(path)
        index_document(path.name, text, metadata)


def main() -> None:
    APP_STATE.reset()
    seed_documents()
    demo_questions = [
        "Can I get a refund for a duplicate purchase?",
        "My account is locked and I changed my phone.",
        "I bought gems but they did not show up.",
        "Delete all my data.",
        "Someone threatened me in chat.",
    ]
    for question in demo_questions[:2]:
        run_chat(ChatRequest(message=question))
    eval_run = run_eval(EvalRunRequest(dataset="mini", retriever_strategy="hybrid_rerank"))
    print("Seeded PlayerSupport AI Copilot demo.")
    print(f"Documents: {len(APP_STATE.documents)}")
    print(f"Chunks: {len(APP_STATE.chunks)}")
    print(f"Sample tickets: {len(APP_STATE.tickets)}")
    print(f"Mini eval: {eval_run['eval_run_id']} {eval_run['scores']}")
    print("Demo questions:")
    for question in demo_questions:
        print(f"- {question}")


if __name__ == "__main__":
    main()
