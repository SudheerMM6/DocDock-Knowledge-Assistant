import { FormEvent, useState } from "react";
import { sendChat, submitFeedback } from "../api/client";
import type { ChatResponse, IssueCategory } from "../types/api";

export function ChatConsole() {
  const [message, setMessage] = useState(
    "How early should a visitor arrive for a scheduled appointment?",
  );
  const [response, setResponse] = useState<ChatResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [feedbackStatus, setFeedbackStatus] = useState<string | null>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    try {
      setResponse(await sendChat(message));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Request failed");
    } finally {
      setLoading(false);
    }
  }

  async function feedback(rating: "up" | "down", issueCategory: IssueCategory = "other") {
    if (!response) return;
    setFeedbackStatus("Saving feedback");
    await submitFeedback({
      message_id: response.message_id,
      trace_id: response.trace_id,
      rating,
      issue_category: issueCategory,
    });
    setFeedbackStatus("Feedback saved");
  }

  return (
    <section className="workspace">
      <div className="panel chat-panel">
        <div className="panel-header">
          <h2>Document Q&amp;A</h2>
          <span className="status">No-key mode ready</span>
        </div>
        <form onSubmit={submit} className="chat-form">
          <textarea value={message} onChange={(event) => setMessage(event.target.value)} />
          <button type="submit" disabled={loading}>{loading ? "Running" : "Ask"}</button>
        </form>
        {error && <p className="error">{error}</p>}
        {response && (
          <div className="answer">
            <div className={`route route-${response.route}`}>{response.route}</div>
            <p>{response.answer}</p>
            <div className="meta-row">
              <span>Confidence {Math.round(response.confidence * 100)}%</span>
              <span>Trace {response.trace_id}</span>
              {response.ticket_id && <span>Ticket {response.ticket_id}</span>}
              {response.handoff_id && <span>Handoff {response.handoff_id}</span>}
            </div>
            <div className="feedback-row">
              <button type="button" onClick={() => feedback("up")}>Helpful</button>
              <button type="button" onClick={() => feedback("down", "wrong_answer")}>Wrong answer</button>
              <button type="button" onClick={() => feedback("down", "missing_citation")}>Missing citation</button>
              <button type="button" onClick={() => feedback("down", "should_have_escalated")}>Should escalate</button>
              {feedbackStatus && <span>{feedbackStatus}</span>}
            </div>
            <h3>Citations</h3>
            <ul>
              {response.citations.map((citation) => <li key={citation}>{citation}</li>)}
            </ul>
          </div>
        )}
      </div>
      <div className="panel evidence-panel">
        <h2>Retrieved Evidence</h2>
        {response?.retrieved_chunks.map((chunk) => (
          <article className="evidence" key={chunk.chunk_id}>
            <div className="evidence-top">
              <strong>#{chunk.final_rank} {chunk.citation}</strong>
              <span>{chunk.section_heading ?? `chunk ${chunk.chunk_index}`}</span>
            </div>
            <p>{chunk.text}</p>
            <div className="score-grid">
              <span>dense {chunk.dense_score}</span>
              <span>bm25 {chunk.bm25_score}</span>
              <span>rrf {chunk.rrf_score}</span>
              <span>rank {chunk.final_rank}</span>
              <span>{chunk.embedding_model}</span>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
