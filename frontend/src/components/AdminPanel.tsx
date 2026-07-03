import { useState } from "react";
import { getDocuments, getFeedback, getLatestEval, getTickets, getTraces } from "../api/client";

type View = "documents" | "tickets" | "feedback" | "latest-eval" | "traces";

const actions: Array<[View, string]> = [
  ["documents", "Documents"],
  ["tickets", "Tickets"],
  ["feedback", "Feedback"],
  ["latest-eval", "Latest eval"],
  ["traces", "Traces"],
];

export function AdminPanel() {
  const [view, setView] = useState<View>("documents");
  const [output, setOutput] = useState<unknown>("Select a view to load operational data.");

  async function load(nextView: View) {
    setView(nextView);
    if (nextView === "documents") setOutput(await getDocuments());
    if (nextView === "tickets") setOutput(await getTickets());
    if (nextView === "feedback") setOutput(await getFeedback());
    if (nextView === "latest-eval") setOutput(await getLatestEval());
    if (nextView === "traces") setOutput(await getTraces());
  }

  return (
    <section className="panel admin-panel">
      <div className="panel-header">
        <h2>Operations</h2>
        <div className="button-row">
          {actions.map(([key, label]) => (
            <button className={view === key ? "selected" : ""} key={key} onClick={() => load(key)}>
              {label}
            </button>
          ))}
        </div>
      </div>
      <pre>{JSON.stringify(output, null, 2)}</pre>
    </section>
  );
}
