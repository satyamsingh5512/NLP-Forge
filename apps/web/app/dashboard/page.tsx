"use client";

import { useEffect, useState } from "react";
import { api, MetricsResponse } from "../../lib/api";

function StatCard({ label, value, sub }: { label: string; value: string | number; sub?: string }) {
  return (
    <div className="bg-zinc-900 border border-zinc-800 rounded-lg p-5">
      <div className="text-2xl font-bold text-emerald-400">{value}</div>
      <div className="text-xs text-zinc-400 mt-1">{label}</div>
      {sub && <div className="text-xs text-zinc-600 mt-0.5">{sub}</div>}
    </div>
  );
}

export default function Dashboard() {
  const [data, setData] = useState<MetricsResponse | null>(null);
  const [lastUpdated, setLastUpdated] = useState<string>("");
  const [error, setError] = useState(false);

  useEffect(() => {
    const loadMetrics = () =>
      api.metrics()
        .then((m) => { setData(m); setError(false); setLastUpdated(new Date().toLocaleTimeString()); })
        .catch(() => setError(true));
    loadMetrics();
    const id = setInterval(loadMetrics, 5000);
    return () => clearInterval(id);
  }, []);

  const taskEntries = data ? Object.entries(data.tasks) : [];

  return (
    <div className="max-w-4xl mx-auto px-6 py-10 space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold">Dashboard</h1>
          <p className="text-zinc-500 text-sm">Live metrics · refreshes every 5s</p>
        </div>
        <div className="text-xs text-zinc-600">
          {error ? <span className="text-red-400">API unreachable</span> : lastUpdated && `Updated ${lastUpdated}`}
        </div>
      </div>

      {/* Top stats */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <StatCard label="Total Requests" value={data?.requests_total ?? "–"} />
        <StatCard label="Cache Hits" value={data?.cache_hits_total ?? "–"} />
        <StatCard label="Cache Misses" value={data?.cache_misses_total ?? "–"} />
        <StatCard
          label="Cache Hit Rate"
          value={data ? `${(data.cache_hit_rate * 100).toFixed(1)}%` : "–"}
        />
      </div>

      {/* Per-task latency */}
      {taskEntries.length > 0 && (
        <div>
          <h2 className="text-sm font-semibold text-zinc-500 uppercase tracking-widest mb-4">Task Latency</h2>
          <div className="border border-zinc-800 rounded-lg overflow-hidden">
            <table className="w-full text-sm">
              <thead className="bg-zinc-900 text-zinc-500 text-xs">
                <tr>
                  <th className="text-left px-4 py-3">Task</th>
                  <th className="text-right px-4 py-3">Requests</th>
                  <th className="text-right px-4 py-3">Avg (ms)</th>
                  <th className="text-right px-4 py-3">p95 (ms)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-zinc-800">
                {taskEntries.map(([task, stats]) => (
                  <tr key={task} className="hover:bg-zinc-900/50">
                    <td className="px-4 py-3 font-mono text-xs text-emerald-400">{task}</td>
                    <td className="px-4 py-3 text-right text-zinc-300">{stats.count}</td>
                    <td className="px-4 py-3 text-right text-zinc-300">{stats.avg_ms}</td>
                    <td className="px-4 py-3 text-right text-zinc-300">{stats.p95_ms}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Task distribution bar chart */}
      {taskEntries.length > 0 && (
        <div>
          <h2 className="text-sm font-semibold text-zinc-500 uppercase tracking-widest mb-4">Task Distribution</h2>
          <div className="space-y-2">
            {(() => {
              const total = taskEntries.reduce((s, [, v]) => s + v.count, 0) || 1;
              return taskEntries.map(([task, stats]) => (
                <div key={task} className="flex items-center gap-3 text-xs">
                  <span className="w-28 text-zinc-400 font-mono shrink-0">{task}</span>
                  <div className="flex-1 bg-zinc-800 rounded-full h-2">
                    <div
                      className="bg-emerald-600 h-2 rounded-full transition-all duration-500"
                      style={{ width: `${(stats.count / total) * 100}%` }}
                    />
                  </div>
                  <span className="w-8 text-right text-zinc-500">{stats.count}</span>
                </div>
              ));
            })()}
          </div>
        </div>
      )}

      {!data && !error && (
        <div className="text-zinc-600 text-sm">Loading metrics…</div>
      )}
    </div>
  );
}
