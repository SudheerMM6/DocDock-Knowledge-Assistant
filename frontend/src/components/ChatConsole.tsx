import { FormEvent, useState } from "react";
import { sendChat, submitFeedback } from "../api/client";
import type { ChatResponse, IssueCategory } from "../types/api";

const EXAMPLE_QUESTIONS = [
  "What is DocDock Knowledge Assistant?",
  "What is the appointment cancellation policy?",
  "How are prescription refill requests handled?",
  "What happens if the answer is not in the documents?",
];

const ROUTE_LABELS = {
  answered: "Grounded answer",
  fallback: "Evidence was too weak",
  escalated: "Escalated for review",
} as const;

export function ChatConsole() {
  const [message, setMessage] = useState("");
  const [response, setResponse] = useState<ChatResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [feedbackStatus, setFeedbackStatus] = useState<string | null>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!message.trim()) return;
    setLoading(true);
    setError(null);
    setFeedbackStatus(null);
    try {
      setResponse(await sendChat(message));
    } catch (err) {
      setError(err instanceof Error ? err.message : "The assistant could not complete the request.");
    } finally {
      setLoading(false);
    }
  }

  async function feedback(rating: "up" | "down", issueCategory: IssueCategory = "other") {
    if (!response) return;
    setFeedbackStatus("Saving feedback");
    try {
      await submitFeedback({
        message_id: response.message_id,
        trace_id: response.trace_id,
        rating,
        issue_category: issueCategory,
      });
      setFeedbackStatus("Feedback saved");
    } catch {
      setFeedbackStatus("Feedback could not be saved");
    }
  }

  return (
    <section className="workspace">
      <div className="panel chat-panel">
        <div className="panel-header">
          <h2>Document Q&amp;A</h2>
          <span className="status">No-key mode ready</span>
        </div>
        <div className="intro-card">
          <h3>Ask questions about the synthetic clinic documents.</h3>
          <p>
            This is a synthetic portfolio/demo system, not medical advice or real clinic
            software.
          </p>
          <div className="example-questions" aria-label="Example questions">
            {EXAMPLE_QUESTIONS.map((question) => (
              <button
                className="example-question"
                key={question}
                onClick={() => setMessage(question)}
                type="button"
              >
                {question}
              </button>
            ))}
          </div>
        </div>
        <form onSubmit={submit} className="chat-form">
          <textarea
            aria-label="Question for DocDock"
            placeholder="Ask about DocDock or a synthetic clinic policy..."
            value={message}
            onChange={(event) => setMessage(event.target.value)}
          />
          <button type="submit" disabled={loading || !message.trim()}>
            {loading ? "Searching documents..." : "Ask DocDock"}
          </button>
        </form>
        {loading && <p className="loading-state">Searching the synthetic document set…</p>}
        {error && <p className="error" role="alert">{error}</p>}
        {response && (
          <div className="answer" aria-live="polite">
            <div className={`route route-${response.route}`}>{ROUTE_LABELS[response.route]}</div>
            {response.handoff_id && (
              <p className="review-note">Human review item created. No message was sent.</p>
            )}
            <p className="answer-copy">{response.answer}</p>
            {response.citations.length > 0 ? (
              <div className="citation-block">
                <h3>Supporting citations</h3>
                <ul>
                  {response.citations.map((citation) => <li key={citation}>{citation}</li>)}
                </ul>
              </div>
            ) : (
              <p className="citation-empty">
                No citations because no supporting document evidence was strong enough.
              </p>
            )}
            <div className="feedback-row">
              <button type="button" onClick={() => feedback("up")}>Helpful</button>
              <button type="button" onClick={() => feedback("down", "wrong_answer")}>Wrong answer</button>
              <button type="button" onClick={() => feedback("down", "missing_citation")}>Missing citation</button>
              <button type="button" onClick={() => feedback("down", "should_have_escalated")}>Should escalate</button>
              {feedbackStatus && <span>{feedbackStatus}</span>}
            </div>
            <details className="debug-details">
              <summary>Advanced details</summary>
              <dl className="debug-grid">
                <div>
                  <dt>Confidence</dt>
                  <dd>{Math.round(response.confidence * 100)}%</dd>
                </div>
                <div>
                  <dt>Trace ID</dt>
                  <dd>{response.trace_id}</dd>
                </div>
                {response.ticket_id && (
                  <div>
                    <dt>Ticket ID</dt>
                    <dd>{response.ticket_id}</dd>
                  </div>
                )}
                {response.handoff_id && (
                  <div>
                    <dt>Handoff ID</dt>
                    <dd>{response.handoff_id}</dd>
                  </div>
                )}
              </dl>
            </details>
          </div>
        )}
      </div>
      <details className="panel evidence-panel">
        <summary>Retrieved Evidence (debug)</summary>
        <div className="evidence-content">
          {!response && (
            <p className="empty-state">Ask a question, then expand this panel to inspect retrieval.</p>
          )}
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
      </details>
    </section>
  );
}
