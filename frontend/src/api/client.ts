import type { IssueCategory } from "../types/api";
import type {
  ChatResponse,
  HandoffListResponse,
  HandoffStatus,
  MetricsResponse,
} from "../types/api";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    ...init,
  });
  if (!response.ok) {
    throw new Error(`${response.status} ${response.statusText}`);
  }
  return response.json() as Promise<T>;
}

export function sendChat(message: string): Promise<ChatResponse> {
  return request<ChatResponse>("/api/chat", {
    method: "POST",
    body: JSON.stringify({ message, top_k: 5 }),
  });
}

export function getMetrics(): Promise<MetricsResponse> {
  return request<MetricsResponse>("/api/metrics");
}

export function getDocuments(): Promise<unknown> {
  return request("/api/documents");
}

export function getTickets(): Promise<unknown> {
  return request("/api/tickets");
}

export function getFeedback(): Promise<unknown> {
  return request("/api/feedback");
}

export function getLatestEval(): Promise<unknown> {
  return request("/api/eval/latest");
}

export function getTraces(): Promise<unknown> {
  return request("/api/traces?limit=25");
}

export function getHandoffs(): Promise<HandoffListResponse> {
  return request<HandoffListResponse>("/api/handoffs");
}

export function updateHandoff(
  handoffId: string,
  status: HandoffStatus,
): Promise<unknown> {
  return request(`/api/handoffs/${handoffId}`, {
    method: "PATCH",
    body: JSON.stringify({ status }),
  });
}

export function submitFeedback(payload: {
  message_id?: string;
  trace_id: string;
  rating: "up" | "down";
  issue_category: IssueCategory;
  correction?: string;
}): Promise<unknown> {
  return request("/api/feedback", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runMiniEval(): Promise<unknown> {
  return request("/api/eval/run", {
    method: "POST",
    body: JSON.stringify({ dataset: "mini", retriever_strategy: "hybrid_rerank", limit: 10 }),
  });
}

export function compareRetrievers(): Promise<unknown> {
  return request("/api/eval/compare-retrievers", {
    method: "POST",
    body: JSON.stringify({ dataset: "mini", limit: 10 }),
  });
}
