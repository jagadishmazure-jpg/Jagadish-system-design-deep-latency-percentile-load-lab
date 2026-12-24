# Jagadish-system-design-deep-latency-percentile-load-lab

By Aventure Cloud

## Latency Percentiles and Load-Test Gates

Percentile calculation (nearest-rank and linear interpolation) over fictional NorthHarvest request latencies, tail-latency summaries, histogram buckets, error-rate calculation, and a load-test threshold gate over p95, p99, and error rate with per-check results.

All data is fictional (NorthHarvest) and offline. Standard library only;
no keys, no live services.

## Run it

```bash
python3 scripts/demo.py
python3 scripts/eval_gate.py
uv run --with pytest python -m pytest -q
```

The demo prints the real behaviour of the code. The evaluation gate checks
that behaviour and prints PASS only when every check holds.

## Layout

- `latency_percentile/core.py` — the implementation
- `tests/test_core.py` — the test suite
- `scripts/demo.py` — runnable demonstration
- `scripts/eval_gate.py` — evaluation gate

## Honest limits

Latencies are supplied numbers, not measurements from a live system; no load is generated against any service. Percentile definitions differ between tools, so both common methods are implemented and named.
