# Reproducibility materials

These materials support the revised RDS evaluation. The original SGX implementation and benchmark log remain unchanged.

## Recompute the SGX table and bootstrap intervals

From this directory, using Python 3:

```bash
python3 parse_archive.py ../benchmark_log.txt /tmp/rds_runs.csv
diff archived_runs.csv /tmp/rds_runs.csv
python3 bootstrap_archive.py archived_runs.csv
```

Expected results are in `archived_runs.csv` and `bootstrap_results.txt`. These are summaries of the original benchmark, not new SGX measurements. The old log's `Security Cover` value is a structural estimate, not a security guarantee.

## Clinical-data-derived native experiment

Requirements: Python 3, a C++14 compiler (g++), curl, gzip, sha256sum, Bash and standard Linux command-line utilities.

```bash
bash reproduce_native.sh
```

The script downloads four tables from the [MIMIC-IV Clinical Database Demo v2.2](https://physionet.org/content/mimic-iv-demo/2.2/), verifies their hashes, maps the records to the fixed C structure, builds the native harness and tests the same projection logic without SGX. Output is written under `reproduction/` by default. An alternate output directory can be supplied as the first argument.

- `dataset.sha256`: source table checksums.
- `prepare_workload.py`: repeatable local record mapping with artificial identity markers and remapped IDs.
- `projection.cpp`, `user_types.h`: projection function and record structures from the original prototype, with the SGX-specific printing wrapper omitted.
- `copy_wrapper.cpp`, `native_test.cpp`: native copy-path and correctness harness.
- `workload_summary.json`, `native_checks.txt`, `native_trials.csv`: aggregate results reported by the revised paper.

Patient-level downloads and generated workload files stay local. Do not commit them. Matching the supplied checksums is required to reproduce the original workload. New performance measurements will vary by host and compiler; no native timing is presented as an SGX timing.

## Regenerate figures

Install NumPy and Matplotlib and run:

```bash
python3 make_figures.py
```

This generates the workflow schematic and the benchmark latency, throughput and paired native timing plots from the supplied aggregate records. The original design architecture illustration remains at the repository root.
