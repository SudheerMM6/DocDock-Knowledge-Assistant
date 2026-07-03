import { useEffect, useState } from "react";
import { getHandoffs, updateHandoff } from "../api/client";
import type { Handoff, HandoffStatus } from "../types/api";

export function HandoffPanel() {
  const [handoffs, setHandoffs] = useState<Handoff[]>([]);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    try {
      const response = await getHandoffs();
      setHandoffs(response.handoffs);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load handoffs");
    }
  }

  async function transition(handoff: Handoff, status: HandoffStatus) {
    await updateHandoff(handoff.id, status);
    await load();
  }

  useEffect(() => {
    void load();
  }, []);

  return (
    <section className="panel handoff-panel">
      <div className="panel-header">
        <div>
          <h2>Human handoffs</h2>
          <p className="panel-copy">Drafts stay internal and are never sent externally.</p>
        </div>
        <button type="button" onClick={load}>Refresh</button>
      </div>
      {error && <p className="error">{error}</p>}
      {!error && handoffs.length === 0 && (
        <p className="empty-state">No handoffs yet. Risky or weak-evidence requests appear here.</p>
      )}
      <div className="handoff-grid">
        {handoffs.map((handoff) => (
          <article className="handoff-card" key={handoff.id}>
            <div className="evidence-top">
              <strong>{handoff.intent}</strong>
              <span className={`route route-${handoff.status}`}>{handoff.status}</span>
            </div>
            <p>{handoff.summary}</p>
            <p><strong>Reason:</strong> {handoff.reason}</p>
            <div className="draft">
              <strong>Unsent draft</strong>
              <p>{handoff.draft_response}</p>
            </div>
            <ul>
              {handoff.retrieved_sources.map((source) => <li key={source}>{source}</li>)}
            </ul>
            <div className="button-row handoff-actions">
              {handoff.status === "open" && (
                <button type="button" onClick={() => transition(handoff, "reviewed")}>
                  Mark reviewed
                </button>
              )}
              {handoff.status === "reviewed" && (
                <button type="button" onClick={() => transition(handoff, "resolved")}>
                  Resolve
                </button>
              )}
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
