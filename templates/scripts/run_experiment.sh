#!/usr/bin/env bash
# One command: offline selftest -> real run -> report.
#   bash scripts/run_experiment.sh                 # selftest, then the real study
#   bash scripts/run_experiment.sh --selftest-only # pipeline check only
#   PUBLISH_DOCS=1 bash scripts/run_experiment.sh  # also copy reports to docs/ (after Gate F)
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== selftest (deterministic mock) =="
python3 scripts/run_trials.py --selftest --out results/selftest/raw.csv
python3 scripts/make_report.py --raw results/selftest/raw.csv --out-dir results/selftest
[[ "${1:-}" == "--selftest-only" ]] && exit 0

echo "== environment =="
{
  echo "date_utc: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "python: $(python3 --version 2>&1)"
  # Add the versions that matter for this study, e.g.:
  # echo "framework: $(docker exec my-proxy pip show some-framework | grep Version)"
  # echo "model: my-model-id"
} > results/versions.txt
cat results/versions.txt

# Start services here if needed, e.g.: docker compose up -d --wait

echo "== trials =="
python3 scripts/run_trials.py --out results/raw.csv

echo "== report =="
python3 scripts/make_report.py --raw results/raw.csv --out-dir results

if [[ "${PUBLISH_DOCS:-0}" == "1" ]]; then
  mkdir -p docs
  cp results/report*.html docs/
  echo "copied reports to docs/"
fi
