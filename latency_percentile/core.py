"""Percentiles, tail summaries, and a load-test threshold gate.

Fictional NorthHarvest latencies supplied as numbers. No load generated.
"""
import math


def percentile_nearest_rank(values, p):
    """Nearest-rank: the smallest value at or above p percent of the data."""
    if not values:
        raise ValueError("values must not be empty")
    if not 0 < p <= 100:
        raise ValueError("p must be in (0, 100]")
    ordered = sorted(values)
    rank = math.ceil(p / 100 * len(ordered))
    return ordered[max(rank, 1) - 1]


def percentile_linear(values, p):
    """Linear interpolation between closest ranks (common tool default)."""
    if not values:
        raise ValueError("values must not be empty")
    if not 0 <= p <= 100:
        raise ValueError("p must be in [0, 100]")
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    position = p / 100 * (len(ordered) - 1)
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[int(position)]
    fraction = position - lower
    return ordered[lower] + fraction * (ordered[upper] - ordered[lower])


def latency_summary(values):
    if not values:
        raise ValueError("values must not be empty")
    return {
        "count": len(values),
        "min": min(values),
        "mean": round(sum(values) / len(values), 2),
        "p50": percentile_nearest_rank(values, 50),
        "p90": percentile_nearest_rank(values, 90),
        "p95": percentile_nearest_rank(values, 95),
        "p99": percentile_nearest_rank(values, 99),
        "max": max(values),
    }


def histogram(values, buckets):
    """Count values into (low, high] style buckets given upper bounds."""
    counts = [0] * (len(buckets) + 1)
    for value in values:
        for i, bound in enumerate(buckets):
            if value <= bound:
                counts[i] += 1
                break
        else:
            counts[-1] += 1
    labels = [f"<={b}" for b in buckets] + [f">{buckets[-1]}"]
    return dict(zip(labels, counts))


def error_rate(total, errors):
    if total <= 0:
        raise ValueError("total must be positive")
    if not 0 <= errors <= total:
        raise ValueError("errors must be between 0 and total")
    return errors / total


def load_test_gate(latencies_ms, total_requests, errors,
                   p95_limit_ms, p99_limit_ms, error_rate_limit):
    """Threshold gate: every check reported, pass only if all pass."""
    summary = latency_summary(latencies_ms)
    rate = error_rate(total_requests, errors)
    checks = [
        {"name": "p95", "actual": summary["p95"], "limit": p95_limit_ms,
         "passed": summary["p95"] <= p95_limit_ms},
        {"name": "p99", "actual": summary["p99"], "limit": p99_limit_ms,
         "passed": summary["p99"] <= p99_limit_ms},
        {"name": "error_rate", "actual": round(rate, 4),
         "limit": error_rate_limit, "passed": rate <= error_rate_limit},
    ]
    return {"passed": all(c["passed"] for c in checks),
            "checks": checks, "summary": summary}


def tail_amplification(values, fanout):
    """Model: a page fanning out to `fanout` calls waits for the slowest.

    If each call independently has a 1% chance of hitting p99, the chance
    at least one does is 1 - 0.99**fanout.
    """
    if fanout < 1:
        raise ValueError("fanout must be at least 1")
    return {"p99_ms": percentile_nearest_rank(values, 99),
            "fanout": fanout,
            "prob_at_least_one_p99": round(1 - 0.99 ** fanout, 4)}


def northharvest_latencies():
    # 100 fictional checkout latencies: mostly fast, a slow tail.
    return [80] * 50 + [120] * 30 + [200] * 10 + [350] * 5 + [600] * 4 + [1500]
