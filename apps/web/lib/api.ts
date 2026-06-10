const BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function post<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`${path} failed: ${res.status}`);
  return res.json();
}

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`);
  if (!res.ok) throw new Error(`${path} failed: ${res.status}`);
  return res.json();
}

// ── Types ─────────────────────────────────────────────────────────────────────

export interface BaseResponse {
  request_id: string;
  cached: boolean;
  latency_ms: number;
}

export interface Entity {
  text: string;
  label: string;
  start: number;
  end: number;
}

export interface Keyword {
  text: string;
  score: number;
}

export interface NERResponse extends BaseResponse {
  entities: Entity[];
}

export interface KeywordsResponse extends BaseResponse {
  items: Keyword[];
}

export interface ReadabilityResponse extends BaseResponse {
  flesch_reading_ease: number;
  fk_grade: number;
  ari: number;
  word_count: number;
  sentence_count: number;
  syllable_count: number;
  reading_time_minutes: number;
}

export interface SummarizeResponse extends BaseResponse {
  text: string;
  provider: string;
}

export interface EmbeddingResponse extends BaseResponse {
  vector: number[];
  dims: number;
  model: string;
}

export interface SimilarityResponse extends BaseResponse {
  score: number;
  model: string;
}

export interface AnalyzeResponse {
  request_id: string;
  cached: boolean;
  latency_ms: number;
  results: Record<string, unknown>;
  meta: { version: string; input_hash: string };
}

export interface MetricsResponse {
  requests_total: number;
  cache_hits_total: number;
  cache_misses_total: number;
  cache_hit_rate: number;
  tasks: Record<string, { count: number; avg_ms: number; p95_ms: number }>;
}

export type TaskName = "ner" | "keywords" | "readability" | "summary" | "embeddings";

// ── API calls ─────────────────────────────────────────────────────────────────

export const api = {
  health: () => get<{ status: string }>("/health"),
  metrics: () => get<MetricsResponse>("/metrics"),
  models: () => get<Record<string, string>>("/models"),

  ner: (text: string) => post<NERResponse>("/ner", { text }),
  keywords: (text: string, top_n = 10) => post<KeywordsResponse>("/keywords", { text, top_n }),
  readability: (text: string) => post<ReadabilityResponse>("/readability", { text }),
  summarize: (text: string, max_sentences = 3) =>
    post<SummarizeResponse>("/summarize", { text, max_sentences }),
  embeddings: (text: string) => post<EmbeddingResponse>("/embeddings", { text }),
  similarity: (text_a: string, text_b: string) =>
    post<SimilarityResponse>("/similarity", { text_a, text_b }),
  analyze: (text: string, tasks: TaskName[], options?: Record<string, unknown>) =>
    post<AnalyzeResponse>("/analyze", { text, tasks, options }),
};
