#!/usr/bin/env python3
"""Percentile bootstrap CIs for archived mean latency and mean throughput.
Resample the 100 run summaries as paired observations; not per-call timestamps.
The intervals are conditional on treating runs as approximately exchangeable.
"""
import csv
import random
import sys
from pathlib import Path

p = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("archived_runs.csv")
with p.open(newline="") as f:
    rows = list(csv.DictReader(f))
assert [int(r["run"]) for r in rows] == list(range(1, 101))
vals = [(float(r["mean_us"]), int(r["ops_per_s"])) for r in rows]
n, B, seed = len(vals), 100_000, 20261218
rng = random.Random(seed)
lat, throughput = [], []
for _ in range(B):
    sample = rng.choices(vals, k=n)
    lat.append(sum(v[0] for v in sample) / n)
    throughput.append(sum(v[1] for v in sample) / n)

def quantile(sorted_values, p):
    k = (len(sorted_values) - 1) * p
    j = int(k)
    return sorted_values[j] + (k - j) * (sorted_values[min(j + 1, len(sorted_values)-1)] - sorted_values[j])

print(f"n={n}; bootstrap replicates={B}; seed={seed}; percentile CI")
for label, values, original in [
    ("mean latency (us/op)", lat, [v[0] for v in vals]),
    ("mean throughput (attempts/s)", throughput, [v[1] for v in vals]),
]:
    values.sort()
    print(f"{label}: mean={sum(original)/n:.6f}, 95% CI=[{quantile(values, .025):.6f}, {quantile(values, .975):.6f}]")
