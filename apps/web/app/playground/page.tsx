"use client";

import { useState } from "react";
import { api, TaskName, AnalyzeResponse } from "../../lib/api";

const ALL_TASKS: TaskName[] = ["ner", "keywords", "readability", "summary", "embeddings"];
const TABS = ["entities", "keywords", "readability", "summary", "embeddings", "raw"] as const;
type Tab = (typeof TABS)[number];

const LABEL_COLORS: Record<string, string> = {
  PERSON: "bg-blue-900 text-blue-200",
  ORG: "bg-purple-900 text-purple-200",
  GPE: "bg-green-900 text-green-200",
  LOC: "bg-teal-900 text-teal-200",
  DATE: "bg-yellow-900 text-yellow-200",
};

export default function Playground() {
  const [text, setText] = useState("");
  const [textB, setTextB] = useState("");
  const [tasks, setTasks] = useState<TaskName[]>(["ner", "keywords", "readability"]);
  const [similarityMode, setSimilarityMode] = useState(false);
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [simScore, setSimScore] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [tab, setTab] = useState<Tab>("raw");

  const toggleTask = (t: TaskName) =>
    setTasks((prev) => (prev.includes(t) ? prev.filter((x) => x !== t) : [...prev, t]));

  const run = async () => {
    if (!text.trim()) return;
    setLoading(true);
    setError(null);
    setResult(null);
    setSimScore(null);
    try {
      if (similarityMode) {
        const r = await api.similarity(text, textB);
        setSimScore(r.score);
      } else {
        const r = await api.analyze(text, tasks);
        setResult(r);
        // auto-select first available tab
        const firstTask = tasks[0];
        const tabMap: Record<TaskName, Tab> = {
          ner: "entities", keywords: "keywords", readability: "readability",
          summary: "summary", embeddings: "embeddings",
        };
        setTab(tabMap[firstTask] ?? "raw");
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "Request failed");
    } finally {
      setLoading(false);
    }
  };

  const curlCmd = similarityMode
    ? `curl -X POST http://localhost:8000/similarity \\\n  -H 'Content-Type: application/json' \\\n  -d '{"text_a": ${JSON.stringify(text)}, "text_b": ${JSON.stringify(textB)}}'`
    : `curl -X POST http://localhost:8000/analyze \\\n  -H 'Content-Type: application/json' \\\n  -d '{"text": ${JSON.stringify(text)}, "tasks": ${JSON.stringify(tasks)}}'`;

  const copyText = (s: string) => navigator.clipboard.writeText(s);

  const res = result?.results ?? {};

  return (
    <div className="max-w-5xl mx-auto px-6 py-10 space-y-6">
      <div className="space-y-1">
        <h1 className="text-xl font-bold">Playground</h1>
        <p className="text-zinc-500 text-sm">Analyze text with the NLPForge API.</p>
      </div>

      {/* Mode toggle */}
      <div className="flex gap-2 text-xs">
        <button
          onClick={() => setSimilarityMode(false)}
          className={`px-3 py-1 rounded-md ${!similarityMode ? "bg-emerald-700 text-white" : "bg-zinc-800 text-zinc-400 hover:bg-zinc-700"}`}
        >
          Analyze
        </button>
        <button
          onClick={() => setSimilarityMode(true)}
          className={`px-3 py-1 rounded-md ${similarityMode ? "bg-emerald-700 text-white" : "bg-zinc-800 text-zinc-400 hover:bg-zinc-700"}`}
        >
          Similarity
        </button>
      </div>

      {/* Text inputs */}
      <div className="space-y-3">
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Enter text to analyze..."
          rows={5}
          className="w-full bg-zinc-900 border border-zinc-700 rounded-lg px-4 py-3 text-sm text-zinc-100 placeholder-zinc-600 focus:outline-none focus:border-emerald-600 resize-none"
        />
        {similarityMode && (
          <textarea
            value={textB}
            onChange={(e) => setTextB(e.target.value)}
            placeholder="Enter second text for comparison..."
            rows={3}
            className="w-full bg-zinc-900 border border-zinc-700 rounded-lg px-4 py-3 text-sm text-zinc-100 placeholder-zinc-600 focus:outline-none focus:border-emerald-600 resize-none"
          />
        )}
      </div>

      {/* Task chips */}
      {!similarityMode && (
        <div className="flex flex-wrap gap-2">
          {ALL_TASKS.map((t) => (
            <button
              key={t}
              onClick={() => toggleTask(t)}
              className={`px-3 py-1 rounded-full text-xs font-medium transition-colors ${
                tasks.includes(t) ? "bg-emerald-700 text-white" : "bg-zinc-800 text-zinc-400 hover:bg-zinc-700"
              }`}
            >
              {t}
            </button>
          ))}
        </div>
      )}

      {/* Action buttons */}
      <div className="flex gap-3">
        <button
          onClick={run}
          disabled={loading || !text.trim()}
          className="px-5 py-2 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-40 disabled:cursor-not-allowed text-white text-sm font-medium rounded-md transition-colors"
        >
          {loading ? "Analyzing…" : "Analyze"}
        </button>
        <button
          onClick={() => copyText(curlCmd)}
          className="px-4 py-2 bg-zinc-800 hover:bg-zinc-700 text-zinc-300 text-xs font-mono rounded-md transition-colors"
        >
          Copy cURL
        </button>
        {result && (
          <button
            onClick={() => copyText(JSON.stringify(result, null, 2))}
            className="px-4 py-2 bg-zinc-800 hover:bg-zinc-700 text-zinc-300 text-xs font-mono rounded-md transition-colors"
          >
            Copy JSON
          </button>
        )}
      </div>

      {error && (
        <div className="bg-red-950 border border-red-800 text-red-300 text-sm px-4 py-3 rounded-lg">{error}</div>
      )}

      {/* Similarity result */}
      {simScore !== null && (
        <div className="bg-zinc-900 border border-zinc-800 rounded-lg p-6 text-center">
          <div className="text-4xl font-bold text-emerald-400">{simScore.toFixed(4)}</div>
          <div className="text-zinc-500 text-sm mt-1">Cosine similarity score</div>
          <div className="mt-2 text-xs text-zinc-600">
            {simScore > 0.9 ? "Very similar" : simScore > 0.7 ? "Moderately similar" : simScore > 0.4 ? "Somewhat related" : "Dissimilar"}
          </div>
        </div>
      )}

      {/* Analyze results */}
      {result && (
        <div className="border border-zinc-800 rounded-lg overflow-hidden">
          {/* Meta bar */}
          <div className="bg-zinc-900 px-4 py-2 flex gap-4 text-xs text-zinc-500 border-b border-zinc-800">
            <span>{result.latency_ms}ms</span>
            <span className={result.cached ? "text-emerald-400" : "text-zinc-500"}>
              {result.cached ? "● cached" : "○ live"}
            </span>
            <span className="font-mono text-zinc-600 truncate">{result.request_id}</span>
          </div>

          {/* Tabs */}
          <div className="flex border-b border-zinc-800 bg-zinc-900">
            {TABS.filter((t) => t === "raw" || (t === "entities" && res.ner) || (t === "keywords" && res.keywords) ||
              (t === "readability" && res.readability) || (t === "summary" && res.summary) ||
              (t === "embeddings" && res.embeddings)).map((t) => (
              <button
                key={t}
                onClick={() => setTab(t)}
                className={`px-4 py-2 text-xs font-medium transition-colors ${
                  tab === t ? "text-emerald-400 border-b-2 border-emerald-400" : "text-zinc-500 hover:text-zinc-300"
                }`}
              >
                {t}
              </button>
            ))}
          </div>

          {/* Tab content */}
          <div className="p-4">
            {tab === "entities" && res.ner && (
              <div className="space-y-2">
                {((res.ner as { entities: Array<{ text: string; label: string }> }).entities).length === 0 ? (
                  <p className="text-zinc-500 text-sm">No entities found.</p>
                ) : (
                  <div className="flex flex-wrap gap-2">
                    {((res.ner as { entities: Array<{ text: string; label: string }> }).entities).map((e, i) => (
                      <span key={i} className={`px-2 py-1 rounded text-xs font-medium ${LABEL_COLORS[e.label] ?? "bg-zinc-800 text-zinc-300"}`}>
                        {e.text} <span className="opacity-60">{e.label}</span>
                      </span>
                    ))}
                  </div>
                )}
              </div>
            )}

            {tab === "keywords" && res.keywords && (
              <div className="flex flex-wrap gap-2">
                {((res.keywords as { items: Array<{ text: string; score: number }> }).items).map((k, i) => (
                  <span key={i} className="px-3 py-1 bg-zinc-800 rounded-full text-xs text-zinc-300">
                    {k.text} <span className="text-zinc-500">{k.score.toFixed(3)}</span>
                  </span>
                ))}
              </div>
            )}

            {tab === "readability" && res.readability && (
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
                {Object.entries(res.readability as Record<string, number>).map(([k, v]) => (
                  <div key={k} className="bg-zinc-900 border border-zinc-800 rounded-lg p-3">
                    <div className="text-lg font-bold text-emerald-400">{typeof v === "number" ? v.toLocaleString() : v}</div>
                    <div className="text-xs text-zinc-500 mt-1">{k.replace(/_/g, " ")}</div>
                  </div>
                ))}
              </div>
            )}

            {tab === "summary" && res.summary && (
              <div className="space-y-2">
                <p className="text-sm text-zinc-200 leading-relaxed">
                  {(res.summary as { text: string }).text}
                </p>
                <p className="text-xs text-zinc-600">Provider: {(res.summary as { provider: string }).provider}</p>
              </div>
            )}

            {tab === "embeddings" && res.embeddings && (
              <div className="space-y-2">
                <p className="text-xs text-zinc-500">
                  {(res.embeddings as { dims: number }).dims}-dimensional vector · model: {(res.embeddings as { model: string }).model}
                </p>
                <pre className="text-xs text-zinc-400 font-mono overflow-x-auto bg-zinc-900 p-3 rounded">
                  [{((res.embeddings as { vector: number[] }).vector).slice(0, 8).map(v => v.toFixed(4)).join(", ")}, ...]
                </pre>
              </div>
            )}

            {tab === "raw" && (
              <pre className="text-xs text-zinc-400 font-mono overflow-x-auto leading-relaxed">
                {JSON.stringify(result, null, 2)}
              </pre>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
