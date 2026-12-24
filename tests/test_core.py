import pytest
from latency_percentile.core import (percentile_nearest_rank,
    percentile_linear, latency_summary, histogram, error_rate,
    load_test_gate, tail_amplification, northharvest_latencies)

def test_p50_nearest_rank():
    assert percentile_nearest_rank(list(range(1, 101)), 50) == 50

def test_p95_nearest_rank():
    assert percentile_nearest_rank(list(range(1, 101)), 95) == 95

def test_p100_is_max():
    assert percentile_nearest_rank([3, 1, 9], 100) == 9

def test_percentile_unsorted_input():
    assert percentile_nearest_rank([9, 1, 5, 3, 7], 60) == 5

def test_percentile_empty_rejected():
    with pytest.raises(ValueError):
        percentile_nearest_rank([], 95)

def test_percentile_bad_p_rejected():
    with pytest.raises(ValueError):
        percentile_nearest_rank([1], 0)
    with pytest.raises(ValueError):
        percentile_nearest_rank([1], 101)

def test_linear_percentile_interpolates():
    assert percentile_linear([0, 100], 50) == pytest.approx(50.0)

def test_linear_percentile_endpoints():
    assert percentile_linear([10, 20, 30], 0) == 10
    assert percentile_linear([10, 20, 30], 100) == 30

def test_linear_single_value():
    assert percentile_linear([42], 95) == 42

def test_summary_of_fictional_latencies():
    s = latency_summary(northharvest_latencies())
    assert s["count"] == 100 and s["min"] == 80 and s["max"] == 1500
    assert s["p50"] == 80 and s["p95"] == 350 and s["p99"] == 600

def test_mean_hides_the_tail():
    s = latency_summary(northharvest_latencies())
    assert s["mean"] < s["p95"]

def test_histogram_counts():
    h = histogram([50, 90, 150, 700, 2000], buckets=[100, 250, 1000])
    assert h == {"<=100": 2, "<=250": 1, "<=1000": 1, ">1000": 1}

def test_histogram_total_matches_input():
    values = northharvest_latencies()
    h = histogram(values, buckets=[100, 250, 500])
    assert sum(h.values()) == len(values)

def test_error_rate_basic():
    assert error_rate(1000, 5) == pytest.approx(0.005)

def test_error_rate_validation():
    with pytest.raises(ValueError):
        error_rate(0, 0)
    with pytest.raises(ValueError):
        error_rate(10, 11)

def test_gate_passes_when_within_limits():
    r = load_test_gate(northharvest_latencies(), 10000, 10,
                       p95_limit_ms=400, p99_limit_ms=800,
                       error_rate_limit=0.01)
    assert r["passed"] is True
    assert all(c["passed"] for c in r["checks"])

def test_gate_fails_on_p99():
    r = load_test_gate(northharvest_latencies(), 10000, 10,
                       p95_limit_ms=400, p99_limit_ms=500,
                       error_rate_limit=0.01)
    assert r["passed"] is False
    failed = [c["name"] for c in r["checks"] if not c["passed"]]
    assert failed == ["p99"]

def test_gate_fails_on_error_rate():
    r = load_test_gate(northharvest_latencies(), 1000, 50,
                       p95_limit_ms=400, p99_limit_ms=800,
                       error_rate_limit=0.01)
    assert r["passed"] is False

def test_gate_at_exact_limit_passes():
    r = load_test_gate(northharvest_latencies(), 1000, 10,
                       p95_limit_ms=350, p99_limit_ms=600,
                       error_rate_limit=0.01)
    assert r["passed"] is True

def test_tail_amplification_probability():
    r = tail_amplification(northharvest_latencies(), fanout=100)
    assert r["prob_at_least_one_p99"] == pytest.approx(0.634, abs=0.001)

def test_tail_amplification_fanout_one():
    r = tail_amplification(northharvest_latencies(), fanout=1)
    assert r["prob_at_least_one_p99"] == pytest.approx(0.01)
