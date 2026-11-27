#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1

# Ensure elan/lake is on PATH if installed in standard location
if [[ -d "${HOME:-}/.elan/bin" ]]; then
  export PATH="${HOME}/.elan/bin:${PATH}"
fi

# Auto-select project virtualenv if present
if [[ -x "$ROOT_DIR/.venv/bin/python" ]]; then
  PYTHON="$ROOT_DIR/.venv/bin/python"
else
  PYTHON="$(command -v python3)"
fi

echo "Using Python: $PYTHON"

# Reject symlinks or stray top-level .py/.lean files directly under audits/
if find "$ROOT_DIR/audits" -type l | grep -q .; then
  echo "ERROR: Symlinks are forbidden anywhere under audits/." >&2
  find "$ROOT_DIR/audits" -type l >&2
  exit 1
fi
if find "$ROOT_DIR/audits" -maxdepth 1 \( -name '*.py' -o -name '*.lean' \) | grep -q .; then
  echo "ERROR: Stray top-level .py or .lean files under audits/ are forbidden (use audits/<suite>/)." >&2
  exit 1
fi

echo "========================================================================"
echo "1. Validating Campaign Claims, Siphon, Tasks & Graveyard"
echo "========================================================================"
"$PYTHON" "$ROOT_DIR/scripts/validate_claims.py"

echo ""
echo "========================================================================"
echo "2. Checking All Lean 4 Audits (Clean Build + Isolated Kernel Axiom Gate)"
echo "========================================================================"
"$PYTHON" "$ROOT_DIR/scripts/check_lean_policy.py"

echo ""
echo "========================================================================"
echo "3. Running Summary Audits & Discovering ALL Python Pytest Suites"
echo "========================================================================"
"$PYTHON" "$ROOT_DIR/audits/02-sec51-clock-bound-hardy/clock_domain_audit.py"
"$PYTHON" "$ROOT_DIR/audits/03-symbolic-checks/symbolic_checks.py"

PY_SUITES_RUN=0
for dir in "$ROOT_DIR"/audits/*/; do
  [[ -d "$dir" ]] || continue
  # Scan ALL depths under $dir (excluding .lake and __pycache__)
  has_py="$(find "$dir" \( -name '.lake' -o -name '__pycache__' \) -prune -o -type f -name '*.py' -print | head -n 1)"
  if [[ -n "$has_py" ]]; then
    tests=()
    while IFS= read -r tf; do
      tests+=("$tf")
    done < <(find "$dir" \( -name '.lake' -o -name '__pycache__' \) -prune -o -type f -name 'test_*.py' -print | sort)
    if [[ ${#tests[@]} -eq 0 ]]; then
      echo "ERROR: Python audit directory $(basename "$dir") has .py files but no test_*.py suite!" >&2
      exit 1
    fi
    echo "Running pytest in $(basename "$dir") (${#tests[@]} test file(s))..."
    "$PYTHON" -m pytest -q -p no:cacheprovider "${tests[@]}"
    PY_SUITES_RUN=$((PY_SUITES_RUN + 1))
  fi
done
if [[ "$PY_SUITES_RUN" -eq 0 ]]; then
  echo "ERROR: No Python audit test suites discovered under audits/*/" >&2
  exit 1
fi
echo "Verified $PY_SUITES_RUN Python audit suite(s) cleanly."

echo ""
echo "========================================================================"
echo "4. Rebuilding Clean Static Site (site/) & Checking Artifacts"
echo "========================================================================"
"$PYTHON" "$ROOT_DIR/scripts/build_site.py"
for f in \
  site/index.html \
  site/join.txt \
  site/CNAME \
  site/_headers \
  site/assets/favicon.svg \
  site/assets/styles.css \
  site/assets/app.js \
  site/api/claims.json \
  site/api/tasks.json \
  site/api/graveyard.json \
  site/audits/01-sec52-finite-dim-lean/Sec52Audit.lean \
  site/audits/02-sec51-clock-bound-hardy/clock_domain_audit.py \
  site/audits/02-sec51-clock-bound-hardy/test_clock_domain_audit.py \
  site/audits/02-sec51-clock-bound-hardy/PROOF.md \
  site/audits/03-symbolic-checks/symbolic_checks.py \
  site/audits/03-symbolic-checks/test_symbolic_checks.py \
  site/audits/04-sec44-open-cut-lean/OpenCutAudit.lean; do
  test -s "$ROOT_DIR/$f" || { echo "Missing or empty build output: $f" >&2; exit 1; }
done
echo "All site artifacts and mirrored audits present and non-empty."

echo ""
echo "========================================================================"
echo "ALL AUDITS & SITE BUILD PASSED."
echo "========================================================================"
