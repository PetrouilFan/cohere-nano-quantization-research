#!/usr/bin/env bash
# Local, no-secrets, CPU-only checks for the curated research repository.
# Works both from an installed package checkout and in no-install source-tree mode.
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
# Make src/ importable for every step (quickstart/workflow/tests/benchmarks) without installation.
export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"
TMP_OUT="${TMPDIR:-/tmp}/cohere_nano_check_$$"
mkdir -p "$TMP_OUT"
PYTHON="${PYTHON:-python3}"
"$PYTHON" -B -m pytest -q -p no:cacheprovider
"$PYTHON" -B examples/quickstart.py --output "$TMP_OUT/quickstart_result.json" >/dev/null
"$PYTHON" -B experiments/reproduce_qdq_rotation_fixture.py --output "$TMP_OUT/reproduction_workflow_result.json" >/dev/null
"$PYTHON" -B benchmarks/verify_records.py
"$PYTHON" -B benchmarks/verify_phase517_aggregates.py
"$PYTHON" -B benchmarks/regenerate_figures.py --out-dir "$TMP_OUT/figures" >/dev/null
"$PYTHON" -B analysis/padding/scripts/reproduce_padding_analysis.py --check >/dev/null
"$PYTHON" -B analysis/padding/scripts/make_padding_figures.py --out-dir "$TMP_OUT/padding_figures" >/dev/null
"$PYTHON" -B analysis/phase5_24/scripts/verify_public_evidence.py >/dev/null
"$PYTHON" -B analysis/phase5_25/scripts/verify_public_evidence.py >/dev/null
"$PYTHON" -B analysis/phase5_25/scripts/regenerate_public_figures.py --out-dir "$TMP_OUT/phase5_25_figures" >/dev/null
"$PYTHON" -B analysis/phase5_26/scripts/verify_public_evidence.py >/dev/null
"$PYTHON" -B analysis/phase5_26/scripts/regenerate_public_figures.py --out-dir "$TMP_OUT/phase5_26_figures" >/dev/null
"$PYTHON" -B analysis/phase5_27/scripts/verify_public_evidence.py >/dev/null
"$PYTHON" -B analysis/phase5_27/scripts/regenerate_public_figure.py --out-dir "$TMP_OUT/phase5_27_figures" >/dev/null
# Regenerate the seven curated CSV tables into a temporary directory (source tree stays clean).
"$PYTHON" -B - "$TMP_OUT" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, 'benchmarks')
import build_tables
build_tables.TABLES = Path(sys.argv[1]) / 'tables'
build_tables.main()
print('tables regenerated in', build_tables.TABLES)
PY
echo "All local checks passed. Temporary outputs: $TMP_OUT"
