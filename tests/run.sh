#!/usr/bin/env bash
# Build the test piece and check it. Usage: tests/run.sh [out_dir]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
S="$ROOT/skills/textbook-style/scripts"
E="$ROOT/tests/example"
OUT="${1:-$ROOT/tests/out}"

PY=(python3)
if ! python3 -c "import markdown_it, matplotlib" 2>/dev/null; then
  if command -v uv >/dev/null; then
    PY=(uv run --quiet --with markdown-it-py --with matplotlib python)
  else
    echo "FAIL: python3 needs markdown-it-py and matplotlib (pip install markdown-it-py matplotlib), or install uv"; exit 1
  fi
fi
command -v node >/dev/null || { echo "FAIL: Node is missing. The math renderer needs it."; exit 1; }

"${PY[@]}" "$E/make_figures.py" >/dev/null
"${PY[@]}" "$S/build_page.py" "$E/piece.md" "$OUT" >/dev/null
"${PY[@]}" "$S/check_page.py" "$OUT" --config "$E/config.json"
"${PY[@]}" - "$OUT/build-report.json" <<'PYEOF'
import json, sys
r = json.load(open(sys.argv[1]))
want = {"formulas": 30, "symbol_links": 40, "term_links": 3}
bad = [f"{k}: {r[k]} (expected at least {v})" for k, v in want.items() if r[k] < v]
bad += [] if r["figures"] == ["iterates.svg"] else ["figure is missing"]
bad += [] if not r["warnings"] else [f"build warnings: {r['warnings']}"]
print(("FAIL: " + "; ".join(bad)) if bad else f"PASS: test piece built: {r['formulas']} formulas, {r['symbol_links']} symbol links, {r['term_links']} term links")
sys.exit(1 if bad else 0)
PYEOF
echo "Page: $OUT/index.html"
