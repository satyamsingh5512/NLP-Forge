import threading
from collections import defaultdict


class MetricsStore:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.requests_total: int = 0
        self.cache_hits_total: int = 0
        self.cache_misses_total: int = 0
        self.task_latencies: dict[str, list[float]] = defaultdict(list)

    def inc_requests(self) -> None:
        with self._lock:
            self.requests_total += 1

    def inc_cache_hit(self) -> None:
        with self._lock:
            self.cache_hits_total += 1

    def inc_cache_miss(self) -> None:
        with self._lock:
            self.cache_misses_total += 1

    def record_latency(self, task: str, ms: float) -> None:
        with self._lock:
            self.task_latencies[task].append(ms)

    def snapshot(self) -> dict:
        with self._lock:
            task_stats = {}
            for task, latencies in self.task_latencies.items():
                if latencies:
                    sorted_l = sorted(latencies)
                    p95_idx = max(0, int(len(sorted_l) * 0.95) - 1)
                    task_stats[task] = {
                        "count": len(latencies),
                        "avg_ms": round(sum(latencies) / len(latencies), 2),
                        "p95_ms": round(sorted_l[p95_idx], 2),
                    }
            total = self.cache_hits_total + self.cache_misses_total
            return {
                "requests_total": self.requests_total,
                "cache_hits_total": self.cache_hits_total,
                "cache_misses_total": self.cache_misses_total,
                "cache_hit_rate": round(self.cache_hits_total / total, 3) if total else 0.0,
                "tasks": task_stats,
            }


metrics = MetricsStore()
