from app.core.config import FALLBACK_ANSWER, settings
from app.core.security import redact_pii
from app.schemas import RetrievedChunk

PROMPT_VERSION = "support_answer_v1"


def generate_answer(
    question: str,
    chunks: list[RetrievedChunk],
    confidence: float,
    force_no_key_mode: bool = False,
) -> str:
    if force_no_key_mode or settings.demo_mode:
        return generate_extractive_answer(chunks, confidence)
    llm_answer = generate_llm_answer(question, chunks, confidence)
    if llm_answer:
        return llm_answer
    return generate_extractive_answer(chunks, confidence)


def generate_extractive_answer(chunks: list[RetrievedChunk], confidence: float) -> str:
    if not chunks or confidence < 0.22:
        return FALLBACK_ANSWER
    sentences: list[str] = []
    for chunk in chunks[:2]:
        first_sentence = chunk.text.split(".")[0].strip()
        if first_sentence and first_sentence not in sentences:
            sentences.append(first_sentence)
    if not sentences:
        return FALLBACK_ANSWER
    return " ".join(sentence + "." for sentence in sentences)


def generate_llm_answer(
    question: str,
    chunks: list[RetrievedChunk],
    confidence: float,
) -> str | None:
    if not settings.openai_api_key or confidence < 0.22 or not chunks:
        return FALLBACK_ANSWER
    try:
        from openai import OpenAI
    except Exception:
        return None

    context = "\n\n".join(
        f"[{chunk.citation}]\n{chunk.text}"
        for chunk in chunks[:4]
    )
    prompt = (
        "You are PlayerSupport AI Copilot. Answer only from the support context. "
        f"If the answer is not supported, return exactly: {FALLBACK_ANSWER}\n"
        "Do not provide mental-health, legal, or safety advice. "
        "Include citations using the bracketed citation names from context.\n\n"
        f"Question: {redact_pii(question)}\n\nContext:\n{context}"
    )
    try:
        client = OpenAI(api_key=settings.openai_api_key)
        response = client.responses.create(
            model=settings.generation_model,
            input=prompt,
            temperature=0,
        )
        answer = response.output_text.strip()
    except Exception:
        return None
    if not answer:
        return None
    if FALLBACK_ANSWER in answer:
        return FALLBACK_ANSWER
    if not any(chunk.citation in answer for chunk in chunks[:4]):
        return None
    return answer
