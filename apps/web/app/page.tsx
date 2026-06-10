const FEATURES = [
  { title: "Named Entity Recognition", desc: "Extract persons, orgs, locations, dates from any text.", badge: "POST /ner" },
  { title: "Keyword Extraction", desc: "Top-N keywords and phrases ranked by frequency.", badge: "POST /keywords" },
  { title: "Readability Analysis", desc: "Flesch, Flesch-Kincaid, ARI, reading time, syllable stats.", badge: "POST /readability" },
  { title: "Summarization", desc: "Gemini-powered abstractive summary with mock fallback.", badge: "POST /summarize" },
  { title: "Text Embeddings", desc: "384-dim vectors via all-MiniLM-L6-v2, cached 7 days.", badge: "POST /embeddings" },
  { title: "Semantic Similarity", desc: "Cosine similarity between two texts using embeddings.", badge: "POST /similarity" },
];

const SAMPLE = `{
  "request_id": "req_a1b2c3",
  "cached": false,
  "latency_ms": 42.1,
  "results": {
    "ner": { "entities": [{ "text": "Apple", "label": "ORG" }] },
    "readability": { "flesch_reading_ease": 61.2, "word_count": 220 },
    "summary": { "text": "A concise summary.", "provider": "gemini" }
  },
  "meta": { "version": "1.0.0", "input_hash": "sha256:e3b0c4..." }
}`;

export default function Home() {
  return (
    <div className="max-w-5xl mx-auto px-6 py-16 space-y-16">
      {/* Hero */}
      <section className="space-y-4">
        <div className="text-xs font-mono text-emerald-400 tracking-widest uppercase">API-first · REST · JSON</div>
        <h1 className="text-4xl font-bold tracking-tight">NLPForge</h1>
        <p className="text-lg text-zinc-400 max-w-xl">
          A FastAPI-based NLP microservices platform. spaCy preprocessing, Redis caching,
          and LLM-powered summarization behind clean REST endpoints.
        </p>
        <div className="flex gap-3 pt-2">
          <a href="/playground" className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white text-sm font-medium rounded-md transition-colors">
            Try Playground →
          </a>
          <a href="/docs" className="px-4 py-2 bg-zinc-800 hover:bg-zinc-700 text-zinc-200 text-sm font-medium rounded-md transition-colors">
            API Docs
          </a>
        </div>
      </section>

      {/* Feature grid */}
      <section>
        <h2 className="text-sm font-semibold text-zinc-500 uppercase tracking-widest mb-6">Endpoints</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {FEATURES.map((f) => (
            <div key={f.badge} className="border border-zinc-800 rounded-lg p-5 space-y-2 hover:border-zinc-600 transition-colors">
              <code className="text-xs text-emerald-400">{f.badge}</code>
              <h3 className="font-semibold text-sm">{f.title}</h3>
              <p className="text-zinc-500 text-xs leading-relaxed">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Sample response */}
      <section>
        <h2 className="text-sm font-semibold text-zinc-500 uppercase tracking-widest mb-4">Sample Response — POST /analyze</h2>
        <pre className="bg-zinc-900 border border-zinc-800 rounded-lg p-5 text-xs text-zinc-300 overflow-x-auto leading-relaxed">
          {SAMPLE}
        </pre>
      </section>

      {/* Stats */}
      <section className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        {[
          { label: "Endpoints", value: "11" },
          { label: "Embedding dims", value: "384" },
          { label: "Cache TTLs", value: "3" },
          { label: "spaCy model", value: "sm" },
        ].map((s) => (
          <div key={s.label} className="border border-zinc-800 rounded-lg p-4 text-center">
            <div className="text-2xl font-bold text-emerald-400">{s.value}</div>
            <div className="text-xs text-zinc-500 mt-1">{s.label}</div>
          </div>
        ))}
      </section>
    </div>
  );
}
