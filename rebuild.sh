#!/usr/bin/env bash
# One command rebuilds everything from the raw files:  ./rebuild.sh
# Needs: PostgreSQL running, DATABASE_URL in .env, the 16 NIC CSV files in data/raw/,
# the eleven peer files in data/raw/peers/2026Q3/,
# and the project's virtual environment in .venv (see README).
set -euo pipefail                    # stop at the first error, unset variable or failed pipe
cd "$(dirname "$0")"                 # work from the repo folder, wherever this is called from (ref 1289a3da3410)
exec > >(tee reports/rebuild_log.txt) 2>&1   # show everything on screen and save a copy
echo "Rebuild run on $(date '+%Y-%m-%d %H:%M %Z')"

PY="${PY:-.venv/bin/python}"         # the project's Python (override with PY=... if needed)
PSQL="psql -d market_risk_lab -X -q -v ON_ERROR_STOP=1"   # -X: ignore ~/.psqlrc; -q: quiet

echo "1/5 Raw files match their SHA-256 checksums (stops if any file changed)"
shasum -a 256 -c --quiet data/raw_checksums.txt
shasum -a 256 -c --quiet data/peers_checksums.txt

echo "2/5 Recreate the tables"
$PSQL -1 -f sql/schema/01_project_a.sql
$PSQL -1 -f sql/schema/03_project_c.sql

echo "3/5 Load the filings (stops if FFIEC 102 does not recompute or an item is missing)"
"$PY" -m mrl.ffiec102
"$PY" -m mrl.fry9c
"$PY" -m mrl.peers

echo "4/5 Charts, and the CSV of every line with its source"
"$PY" -m mrl.plots
"$PY" -m mrl.bell_curve
"$PY" -m mrl.peers_plot
$PSQL -f sql/queries/a7_export_lines.sql > reports/ffiec102_bofa_8q.csv
$PSQL -f sql/queries/c0_export_lines.sql > reports/ffiec102_peers_2026Q3.csv

echo "5/5 Checks and analysis queries (stops if a check returns CHECK)"
for f in sql/queries/a*_*.sql sql/queries/c*_*.sql; do
  [[ "$f" == *export_lines.sql ]] && continue   # the two exports already ran in step 4
  echo "== $f"
  out=$($PSQL -f "$f")               # keep the query's output in a variable
  echo "$out"
  if grep -q CHECK <<<"$out"; then   # a5 and a8 print CHECK when a quarter fails
    echo "STOPPED: $f has a quarter marked CHECK"
    exit 1
  fi
done
echo "Done."
