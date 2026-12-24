import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from latency_percentile.core import northharvest_latencies, latency_summary, load_test_gate
s = latency_summary(northharvest_latencies())
assert (s["p50"], s["p95"], s["p99"]) == (80, 350, 600)
assert load_test_gate(northharvest_latencies(), 10000, 10, 400, 800, 0.01)["passed"]
assert not load_test_gate(northharvest_latencies(), 10000, 10, 400, 500, 0.01)["passed"]
print("PASS latency gate: percentiles and threshold checks verified")
