import type { MetricsResponse } from "../types/api";

interface Props {
  metrics: MetricsResponse | null;
}

export function MetricStrip({ metrics }: Props) {
  const values = [
    ["Docs", metrics?.documents ?? 0],
    ["Chunks", metrics?.chunks ?? 0],
    ["Retrieval", `${Math.round((metrics?.retrieval_success_rate ?? 0) * 100)}%`],
    ["Fallback", `${Math.round((metrics?.fallback_rate ?? 0) * 100)}%`],
    ["Escalations", metrics?.escalation_count ?? 0],
    ["p95", `${metrics?.p95_latency_ms ?? 0}ms`],
  ];
  return (
    <section className="metric-strip">
      {values.map(([label, value]) => (
        <div className="metric" key={label}>
          <span>{label}</span>
          <strong>{value}</strong>
        </div>
      ))}
    </section>
  );
}
