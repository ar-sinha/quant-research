#!/usr/bin/env bash
# Rerun study 003 from public sources. Usage: ./run.sh PRICE_REPO WORK_DIR [START END PROCS]
#   PRICE_REPO  clone of the price repository named in data/README.md
#   WORK_DIR    where intermediate files and results go (nothing in this repository is overwritten)
# Keep the default dates to reproduce the study: 04_review.py corrects drafts by row number,
# so a different headline period would apply those corrections to the wrong rows.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PRICES=$(cd "$1" && pwd); W=$2; START=${3:-20200101}; END=${4:-20261215}; PROCS=${5:-4}
mkdir -p "$W/days" "$W/fo" "$W/results"; cd "$W"
rm -rf scripts; cp -r "$HERE/scripts" scripts   # the scripts expect to run from the working folder
python scripts/01_collect_headlines.py "$START" "$END" days "$PROCS"
python scripts/02_build_fo_prices.py "$PRICES/data" fo "$PROCS"
python scripts/futs.py
python scripts/cand.py days cand.jsonl
python scripts/03_parse.py cand.jsonl draft.tsv intraday.jsonl
python scripts/04_review.py draft.tsv calls.csv
python scripts/05_optpx.py
python scripts/06_score.py calls.csv scored_o.parquet o 1
python scripts/06_score.py calls.csv scored_c.parquet c 1
python scripts/06_score.py calls.csv scored_ns.parquet o 0
python scripts/07_intraday.py intraday.jsonl intraday_scored.csv
python scripts/08_analyse.py scored_o.parquet results
python scripts/09_robust.py scored_o.parquet scored_c.parquet scored_ns.parquet results
python scripts/10_charts.py results
