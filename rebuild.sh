#!/usr/bin/env bash
# One command rebuilds everything from the raw files:  ./rebuild.sh
# Needs: PostgreSQL running, DATABASE_URL in .env, the 16 NIC CSV files in data/raw/,
# and the project's virtual environment in .venv (see README).
set -euo pipefail                    # stop at the first error, unset variable or failed pipe
cd "$(dirname "$0")"                 # work from the repo folder, wherever this is called from
exec > >(tee reports/rebuild_log.txt) 2>&1   # show everything on screen and save a copy
echo "Rebuild run on $(date '+%Y-%m-%d %H:%M %Z')"

PY="${PY:-.venv/bin/python}"         # the project's Python (override with PY=... if needed)
PSQL="psql -d market_risk_lab -X -q -v ON_ERROR_STOP=1"   # -X: ignore ~/.psqlrc; -q: quiet

echo "1/5 Raw files match their SHA-256 checksums (stops if any file changed)"
shasum -a 256 -c --quiet data/raw_checksums.txt

echo "2/5 Recreate the tables"
$PSQL -1 -f sql/schema/01_project_a.sql

echo "3/5 Load and reconcile both filings (the loader stops if any quarter fails)"
"$PY" -m mrl.ffiec102
"$PY" -m mrl.fry9c

echo "4/5 Charts, and the CSV of every line with its source"
"$PY" -m mrl.plots
$PSQL -f sql/queries/a7_export_lines.sql > reports/ffiec102_bofa_8q.csv

echo "5/5 Checks and analysis queries"
for f in sql/queries/a[1-6]_*.sql; do
  echo "== $f"
  $PSQL -f "$f"
done
echo "Done."
