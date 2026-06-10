const ENDPOINTS = [
  { method: "GET", path: "/health", desc: "Liveness check. Always returns 200." },
  { method: "GET", path: "/ready", desc: "Readiness check. 503 until models are loaded." },
  { method: "GET", path: "/metrics", desc: "In-process counters: requests, cache hits, latency." },
  { method: "GET", path: "/models", desc: "Loaded model names and provider info." },
  { method: "POST", path: "/ner", desc: "Named entity recognition via spaCy." },
  { method: "POST", path: "/keywords", desc: "Keyword extraction with scores." },
  { method: "POST", path: "/readability", desc: "Flesch, FK grade, ARI, reading time." },
  { method: "POST", path: "/summarize", desc: "Abstractive summary via Gemini (or mock)." },
  { method: "POST", path: "/embeddings", desc: "384-dim vector via all-MiniLM-L6-v2." },
  { method: "POST", path: "/similarity", desc: "Cosine similarity between two texts." },
  { method: "POST", path: "/analyze", desc: "Combined endpoint — run multiple tasks in one call." },
];

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function Docs() {
  return (
    <div className="max-w-4xl mx-auto px-6 py-10 space-y-10">
      <div>
        <h1 className="text-xl font-bold">API Reference</h1>
        <p className="text-zinc-500 text-sm mt-1">
          Interactive docs:{" "}
          <a href={`${API_URL}/docs`} target="_blank" rel="noreferrer" className="text-emerald-400 hover:underline">
            {API_URL}/docs
          </a>
        </p>
      </div>

      {/* Endpoint table */}
      <div className="border border-zinc-800 rounded-lg overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-zinc-900 text-zinc-500 text-xs">
            <tr>
              <th className="text-left px-4 py-3">Method</th>
              <th className="text-left px-4 py-3">Path</th>
              <th className="text-left px-4 py-3">Description</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-zinc-800">
            {ENDPOINTS.map((e) => (
              <tr key={e.path} className="hover:bg-zinc-900/50">
                <td className="px-4 py-3">
                  <span className={`text-xs font-mono font-bold ${e.method === "GET" ? "text-blue-400" : "text-emerald-400"}`}>
                    {e.method}
                  </span>
                </td>
                <td className="px-4 py-3 font-mono text-xs text-zinc-300">{e.path}</td>
                <td className="px-4 py-3 text-xs text-zinc-500">{e.desc}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* cURL examples */}
      <div>
        <h2 className="text-sm font-semibold text-zinc-500 uppercase tracking-widest mb-4">Example Requests</h2>
        <div className="space-y-4">
          {[
            {
              title: "Named Entity Recognition",
              curl: `curl -X POST ${API_URL}/ner \\\n  -H 'Content-Type: application/json' \\\n  -d '{"text": "Apple was founded by Steve Jobs in Cupertino."}'`,
            },
            {
              title: "Combined Analysis",
              curl: `curl -X POST ${API_URL}/analyze \\\n  -H 'Content-Type: application/json' \\\n  -d '{"text": "Your text here", "tasks": ["ner", "keywords", "readability"]}'`,
            },
            {
              title: "Semantic Similarity",
              curl: `curl -X POST ${API_URL}/similarity \\\n  -H 'Content-Type: application/json' \\\n  -d '{"text_a": "The cat sat on the mat.", "text_b": "A feline rested on the rug."}'`,
            },
          ].map((ex) => (
            <div key={ex.title}>
              <div className="text-xs text-zinc-400 mb-1">{ex.title}</div>
              <pre className="bg-zinc-900 border border-zinc-800 rounded-lg px-4 py-3 text-xs text-zinc-300 overflow-x-auto">
                {ex.curl}
              </pre>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
