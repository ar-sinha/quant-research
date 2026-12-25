#!/usr/bin/env bash
# Rerun study 002 from public sources. Usage: ./run.sh PRICE_REPO REF_DIR NIFTY_CSV WORK_DIR [START END PROCS]
#   PRICE_REPO  clone of the price repository named in data/README.md
#   REF_DIR     folder holding NSE's EQUITY_L.csv, symbolchange.csv and namechange.csv
#   NIFTY_CSV   Nifty 50 daily closes with a date and a close column
#   WORK_DIR    where intermediate files and results go (nothing in this repository is overwritten)
# The full period (the default) takes about an hour, mostly downloading headlines.
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)/scripts"
PRICES=$1; REF=$2; NIFTY=$3; W=$4; START=${5:-20200101}; END=${6:-20251223}; PROCS=${7:-4}
mkdir -p "$W/days" "$W/results" "$W/results/all_calls"
python "$S/01_collect_headlines.py" "$START" "$END" "$W/days" "$PROCS"
[ -f "$W/prices.parquet" ] || python "$S/02_build_prices.py" "$PRICES/Day_Delivery/NSE" "$W" "$REF"
python "$S/03_parse_calls.py" "$W/days" "$W/raw_calls.parquet"
python "$S/04_map_symbols.py" "$W/raw_calls.parquet" "$W/prices.parquet" "$REF" "$W/calls_mapped.parquet"
python "$S/05_free_text_calls.py" "$W/days" "$W/prices.parquet" "$REF" "$W/free.parquet"
for H in 365 182; do
  python "$S/06_score.py" "$W/prices.parquet" "$W/calls_mapped.parquet" "$W/free.parquet" "$NIFTY" "$W" "$H"
done
python "$S/07_analyse.py" "$W/scored_365.parquet" "$W/scored_182.parquet" "$W/results" 0.10
python "$S/07_analyse.py" "$W/scored_365.parquet" "$W/scored_182.parquet" "$W/results/all_calls"
python "$S/08_charts.py" "$W/results"
