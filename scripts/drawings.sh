#!/usr/bin/env bash
# Checks the plan, draws the 13 sheets and turns them into PNG files, one after another. Usage: bash scripts/drawings.sh [PYTHON WITH NUMPY]
set -e; cd "$(dirname "$0")/.."; PY=${1:-${BLENDER_PYTHON:-python}}; INK="${INKSCAPE:-/c/Program Files/Inkscape/bin/inkscape}"
"$PY" -X utf8 -B scripts/check_plan.py docs/v3/plan_check.json | grep -E "EDGES|HEADROOM|PLAN|^   " || true
python -X utf8 -B scripts/draw_plan.py docs/v3/drawings | tail -1
for f in docs/v3/drawings/*.svg; do p=${f%.svg}.png; rm -f "$p"; "$INK" "$f" -w 1700 -o "$p" 2>/dev/null; [ -s "$p" ] || { echo "MISSING $p"; exit 1; }; done
echo "SHEETS $(ls docs/v3/drawings/*.png | wc -l)"
