#!/bin/bash
# This is a native-only run. It does not measure SGX or prove confidentiality.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
out="$(realpath -m "${1:-$here/reproduction}")"
mkdir -p "$out/data"
cd "$out"
base=https://physionet.org/files/mimic-iv-demo/2.2/hosp
for name in patients admissions diagnoses_icd d_icd_diagnoses; do
  if [ ! -s "data/$name.csv.gz" ]; then
    curl -fL --retry 3 "$base/$name.csv.gz" -o "data/$name.csv.gz"
  fi
  gzip -t "data/$name.csv.gz"
done
sha256sum -c "$here/dataset.sha256"
python3 "$here/prepare_workload.py" data workload.tsv > workload_summary.json
for src in projection copy_wrapper native_test; do
  g++ -O2 -std=c++14 -Wall -Wextra -c "$here/$src.cpp" -o "$src.o"
done
g++ -o native_test projection.o copy_wrapper.o native_test.o
./native_test workload.tsv > native_trials.csv 2>native_checks.txt
cat native_checks.txt
echo "New native run saved to $out; keep patient-level data and workload.tsv local."
