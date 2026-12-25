#!/usr/bin/env bash
# Rerun study 001 once the files described in data/README.md are in data/. Overwrites results/.
set -euo pipefail
cd "$(dirname "$0")/scripts"
for s in 02_returns 03_pe 04_checks 05_charts; do python "$s.py" ..; done
