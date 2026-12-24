import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from latency_percentile.core import northharvest_latencies, latency_summary, histogram, load_test_gate, tail_amplification
latencies = northharvest_latencies()
print("fictional checkout latencies summary:", latency_summary(latencies))
print("histogram:", histogram(latencies, buckets=[100, 250, 500, 1000]))
result = load_test_gate(latencies, total_requests=10000, errors=10,
                        p95_limit_ms=400, p99_limit_ms=800, error_rate_limit=0.01)
for check in result["checks"]:
    print(f"gate check {check['name']:11s} actual={check['actual']} limit={check['limit']} passed={check['passed']}")
print("gate passed:", result["passed"])
strict = load_test_gate(latencies, 10000, 10, p95_limit_ms=400, p99_limit_ms=500, error_rate_limit=0.01)
print("with p99 limit tightened to 500ms, gate passed:", strict["passed"])
print("tail amplification at fanout=100:", tail_amplification(latencies, 100))
print("Note: supplied numbers, not live measurements; no load generated.")
