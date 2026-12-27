#!/usr/bin/env bash
# Usage: ./run.sh HIST S001 DAILY US49 [WORK]   (see data/README.md)
set -euo pipefail
abs() { realpath "$1"; }
export HIST=$(abs "$1") CASH=$(abs "$2")/cash1d_price.csv; S001=$(abs "$2") DAILY=$(abs "$3") US49=$(abs "$4")
export WORK=${5:-/tmp/study004}; mkdir -p "$WORK/page"; WORK=$(abs "$WORK")
cd "$(dirname "$0")"; export RES=$PWD/results; mkdir -p results; cd scripts
python 01_check_data.py "$S001" "$DAILY"
python 02_existence.py
python 03_design.py
python 04_holdout.py
python 05_robustness.py
python 06_us_check.py "$US49"
python 07_extra.py
python 08_outputs.py "$WORK/page"
