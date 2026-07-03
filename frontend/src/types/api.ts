export type Route = "answered" | "fallback" | "escalated";
export type IssueCategory =
  | "wrong_answer"
  | "missing_citation"
  | "bad_retrieval"
  | "hallucination"
  | "should_have_escalated"
  | "other";

export interface RetrievedChunk {
  chunk_id: string;
  document_id: string;
  text: string;
  citation: string;
  metadata: Record<string, unknown>;
  chunk_index: number;
  section_heading?: string;
  embedding_provider: string;
  embedding_model: string;
  dense_score: number;
  bm25_score: number;
  rrf_score: number;
  rerank_score: number;
  final_rank: number;
}

export interface ChatResponse {
  message_id: string;
  answer: string;
  citations: string[];
  confidence: number;
  route: Route;
  ticket_id?: string;
  handoff_id?: string;
  classifications: Record<string, unknown>;
  retrieved_chunks: RetrievedChunk[];
  prompt_versions: Record<string, string>;
  fallback_reason?: string;
  trace_id: string;
}

export interface MetricsResponse {
  documents: number;
  chunks: number;
  retrieval_success_rate: number;
  fallback_rate: number;
  escalation_count: number;
  eval_pass_rate: number;
  p50_latency_ms: number;
  p95_latency_ms: number;
  estimated_cost: number;
  error_rate: number;
}

export type HandoffStatus = "open" | "reviewed" | "resolved";

export interface Handoff {
  id: string;
  status: HandoffStatus;
  summary: string;
  reason: string;
  intent: string;
  confidence: number;
  trace_id: string;
  retrieved_sources: string[];
  draft_response: string;
  created_at: string;
  updated_at: string;
}

export interface HandoffListResponse {
  handoffs: Handoff[];
}
