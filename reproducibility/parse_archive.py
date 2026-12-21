#!/usr/bin/env python3
"""Recompute frozen table statistics from the archived aggregate benchmark log."""
import csv, math, pathlib, re, statistics as st, sys
p = pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "benchmark_log.txt")
output = pathlib.Path(sys.argv[2] if len(sys.argv)>2 else "archived_runs_recomputed.csv")
pattern = (r"--- RUN #(\d+) ---[\s\S]*?Avg Latency\s*\|\s*([\d.]+) us"
           r"[\s\S]*?Throughput\s*\|\s*(\d+) Ops"
           r"[\s\S]*?System RAM Used\s*\|\s*(\d+) KB"
           r"[\s\S]*?Security Cover\s*\|\s*([\d.]+)")
rows = [(int(n),float(a),int(b),int(c),float(d)) for n,a,b,c,d in re.findall(pattern,p.read_text())]
assert [r[0] for r in rows] == list(range(1,101)), "Missing or duplicate archived run"
with output.open("w",newline="") as f:
    w=csv.writer(f,lineterminator="\n")
    w.writerow(["run","mean_us","ops_per_s","rss_delta_kb","legacy_estimate_percent"])
    w.writerows(rows)
for label,i in [("run mean latency (us)",1),("attempts/s",2),("host process RSS delta (KB)",3)]:
    x=sorted(r[i] for r in rows)
    print(label,dict(n=len(x),mean=st.mean(x),sample_sd=st.stdev(x),median=st.median(x),
                     minimum=min(x),maximum=max(x),p95=x[math.ceil(.95*len(x))-1],
                     p99=x[math.ceil(.99*len(x))-1]))
print("Legacy Security Cover is an estimate from the old program, not measured confidentiality.")
