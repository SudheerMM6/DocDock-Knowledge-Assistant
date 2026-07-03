import { useEffect, useState } from "react";
import { getMetrics } from "./api/client";
import { AdminPanel } from "./components/AdminPanel";
import { ChatConsole } from "./components/ChatConsole";
import { EvalPanel } from "./components/EvalPanel";
import { HandoffPanel } from "./components/HandoffPanel";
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
          <h1>DocDock Knowledge Assistant</h1>
          <p>
            Keyless synthetic clinic document retrieval with inline citations, deterministic
            evaluations, redacted traces, and human review.
          </p>
        </div>
        <button onClick={() => getMetrics().then(setMetrics)}>Refresh metrics</button>
      </header>
      <MetricStrip metrics={metrics} />
      <ChatConsole />
      <HandoffPanel />
      <AdminPanel />
      <EvalPanel />
    </main>
  );
}
