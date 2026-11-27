#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1

# Ensure elan/lake is on PATH if installed in standard location
if [[ -d "${HOME:-}/.elan/bin" ]]; then
  export PATH="${HOME}/.elan/bin:${PATH}"
fi

# Fail closed if any virtual environment or pyvenv.cfg file is git-tracked (prevents PR CI bypass)
if [[ -e "$ROOT_DIR/.git" ]]; then
  tracked_venv="$(git -C "$ROOT_DIR" ls-files -- .venv pyvenv.cfg '*/pyvenv.cfg')"
  if [[ -n "$tracked_venv" ]]; then
    echo "ERROR: Git-tracked virtual environment or pyvenv.cfg files are forbidden:" >&2
    printf '%s\n' "$tracked_venv" >&2
    exit 1
  fi
fi

# Select Python securely:
# - In CI (CI=true / GITHUB_ACTIONS=true), forbid any in-repo .venv and always use PATH python3.
# - Locally, respect an explicitly activated external/untracked VIRTUAL_ENV first, then a genuine
#   untracked, non-symlink in-repo .venv, then PATH python3.
if [[ "${CI:-}" == "true" || "${GITHUB_ACTIONS:-}" == "true" ]]; then
  if [[ -e "$ROOT_DIR/.venv" || -L "$ROOT_DIR/.venv" ]]; then
    echo "ERROR: In-repo .venv is forbidden in CI environments." >&2
    exit 1
  fi
  PYTHON="$(command -v python3)"
elif [[ -n "${VIRTUAL_ENV:-}" && -x "${VIRTUAL_ENV}/bin/python" && -f "${VIRTUAL_ENV}/pyvenv.cfg" && ! -L "${VIRTUAL_ENV}/pyvenv.cfg" ]]; then
  venv_real="$(cd "${VIRTUAL_ENV}" && pwd -P)"
  root_real="$(cd "$ROOT_DIR" && pwd -P)"
  if [[ "$venv_real" == "$root_real" || "$venv_real" == "$root_real/audits"* || "$venv_real" == "$root_real/scripts"* || "$venv_real" == "$root_real/campaigns"* || "$venv_real" == "$root_real/site"* || "$venv_real" == "$root_real/protocol"* ]]; then
    echo "ERROR: Refusing VIRTUAL_ENV inside repository root or source/audit subtree: $venv_real" >&2
    exit 1
  fi
  if [[ "$venv_real" == "$root_real/"* && -e "$ROOT_DIR/.git" ]]; then
    rel_venv="${venv_real#"$root_real/"}"
    if [[ -n "$(git -C "$ROOT_DIR" ls-files -- "$rel_venv")" ]]; then
      echo "ERROR: Refusing git-tracked VIRTUAL_ENV inside repository: $rel_venv" >&2
      exit 1
    fi
  fi
  PYTHON="${VIRTUAL_ENV}/bin/python"
elif [[ -d "$ROOT_DIR/.venv" && ! -L "$ROOT_DIR/.venv" && -f "$ROOT_DIR/.venv/pyvenv.cfg" && ! -L "$ROOT_DIR/.venv/pyvenv.cfg" && -x "$ROOT_DIR/.venv/bin/python" ]]; then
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
"$PYTHON" "$ROOT_DIR/scripts/run_pytest_witnesses.py"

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
