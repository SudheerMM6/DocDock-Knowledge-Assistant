import { useEffect, useState } from "react";
import { getMetrics } from "./api/client";
import { AdminPanel } from "./components/AdminPanel";
import { ChatConsole } from "./components/ChatConsole";
import { EvalPanel } from "./components/EvalPanel";
import { MetricStrip } from "./components/MetricStrip";
import type { MetricsResponse } from "./types/api";
import "./styles.css";

export default function App() {
  const [metrics, setMetrics] = useState<MetricsResponse | null>(null);

  useEffect(() => {
    getMetrics().then(setMetrics).catch(() => setMetrics(null));
  }, []);

  return (
    <main>
      <header className="app-header">
        <div>
          <h1>PlayerSupport AI Copilot</h1>
          <p>Grounded support automation with citations, escalation, evals, and trace-ready metrics.</p>
        </div>
        <button onClick={() => getMetrics().then(setMetrics)}>Refresh metrics</button>
      </header>
      <MetricStrip metrics={metrics} />
      <ChatConsole />
      <AdminPanel />
      <EvalPanel />
    </main>
  );
}
