#!/usr/bin/env bash
set -euo pipefail

unset CDPATH || true
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ROOT_REAL="$(cd "$ROOT_DIR" && pwd -P)"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONPATH PYTHONSTARTUP PYTHONUSERBASE PYTHONHOME PYTHONPLATLIBDIR PYTHONINSPECT PYTHONSAFEPATH PYTEST_ADDOPTS PYTEST_PLUGINS || true

# Ensure elan/lake is on PATH if installed in standard location
if [[ -d "${HOME:-}/.elan/bin" ]]; then
  export PATH="${HOME}/.elan/bin:${PATH}"
fi

_ascii_lower() {
  printf '%s' "$1" | LC_ALL=C tr 'A-Z' 'a-z'
}

ROOT_LC="$(_ascii_lower "$ROOT_REAL")"

_has_tracked_prefix_icase() {
  local prefix_lc="$1"
  [[ -e "$ROOT_DIR/.git" ]] || return 1
  git -C "$ROOT_DIR" ls-files -z >/dev/null
  local p p_lc
  while IFS= read -r -d '' p; do
    p_lc="$(_ascii_lower "$p")"
    if [[ "$p_lc" == "$prefix_lc" || "$p_lc" == "$prefix_lc/"* ]]; then
      return 0
    fi
  done < <(git -C "$ROOT_DIR" ls-files -z)
  return 1
}

# Fail closed if any virtual environment, pyvenv.cfg, .pth, or sitecustomize/usercustomize
# file is git-tracked at ANY depth or casing (NUL-delimited ls-files -z eliminates Git C-quoting).
if [[ -e "$ROOT_DIR/.git" ]]; then
  git -C "$ROOT_DIR" ls-files -z >/dev/null
  tracked_bad=()
  while IFS= read -r -d '' p; do
    p_lc="$(_ascii_lower "$p")"
    rem="$p_lc"
    bad=0
    while :; do
      seg="${rem%%/*}"
      case "$seg" in
        .venv|pyvenv.cfg|sitecustomize.py|usercustomize.py) bad=1 ;;
      esac
      if [[ "$rem" != */* ]]; then
        case "$seg" in
          *.pth) bad=1 ;;
        esac
        break
      fi
      rem="${rem#*/}"
    done
    if [[ "$bad" -eq 1 ]]; then
      tracked_bad+=("$p")
    fi
  done < <(git -C "$ROOT_DIR" ls-files -z)
  if [[ "${#tracked_bad[@]}" -gt 0 ]]; then
    echo "ERROR: Git-tracked virtual environment, pyvenv.cfg, .pth, or sitecustomize/usercustomize files are forbidden:" >&2
    printf '%s\n' "${tracked_bad[@]}" >&2
    exit 1
  fi
fi

IN_CI=0
if [[ "${CI:-}" == "true" || "${CI:-}" == "1" || "${GITHUB_ACTIONS:-}" == "true" ]]; then
  IN_CI=1
fi

_validate_in_repo_venv_dir() {
  local raw_dir="$1"
  local label="$2"
  local trimmed="$raw_dir"
  while [[ "$trimmed" == */ && "$trimmed" != "/" ]]; do
    trimmed="${trimmed%/}"
  done
  if [[ ! -d "$trimmed" ]]; then
    echo "ERROR: $label directory does not exist: $raw_dir" >&2
    exit 1
  fi
  local dir_real dir_lc sub rel_lc cur cur_real cur_lc parent parent_real parent_lc
  dir_real="$(cd "$trimmed" && pwd -P)"
  dir_lc="$(_ascii_lower "$dir_real")"

  # Reject any symlink component residing inside the repository even if its target points outside
  cur="$trimmed"
  while [[ -n "$cur" && "$cur" != "/" && "$cur" != "." ]]; do
    parent="$(dirname "$cur")"
    if [[ -d "$parent" ]]; then
      parent_real="$(cd "$parent" && pwd -P)"
      parent_lc="$(_ascii_lower "$parent_real")"
      if [[ "$parent_lc" == "$ROOT_LC" || "$parent_lc" == "$ROOT_LC/"* ]]; then
        if [[ -L "$cur" ]]; then
          echo "ERROR: Refusing symlinked in-repo $label component: $cur" >&2
          exit 1
        fi
      fi
    fi
    if [[ "$parent" == "$cur" ]]; then
      break
    fi
    cur="$parent"
  done

  if [[ "$dir_lc" != "$ROOT_LC" && "$dir_lc" != "$ROOT_LC/"* ]]; then
    return 0
  fi
  if [[ "$IN_CI" -eq 1 ]]; then
    echo "ERROR: Refusing in-repo $label in CI environments: $dir_real" >&2
    exit 1
  fi
  if [[ "$dir_lc" == "$ROOT_LC" ]]; then
    echo "ERROR: Refusing $label equal to repository root: $dir_real" >&2
    exit 1
  fi
  for sub in audits scripts campaigns site site_src protocol .github .git; do
    if [[ "$dir_lc" == "$ROOT_LC/$sub" || "$dir_lc" == "$ROOT_LC/$sub/"* ]]; then
      echo "ERROR: Refusing $label inside forbidden repository subtree ($sub): $dir_real" >&2
      exit 1
    fi
  done
  # Reject any symlink at trimmed or any intermediate component resolving inside the repository
  cur="$trimmed"
  while [[ -n "$cur" && "$cur" != "/" && "$cur" != "." ]]; do
    if [[ -L "$cur" ]]; then
      echo "ERROR: Refusing symlinked in-repo $label component: $cur" >&2
      exit 1
    fi
    parent="$(dirname "$cur")"
    if [[ "$parent" == "$cur" || ! -d "$parent" ]]; then
      break
    fi
    cur_real="$(cd "$parent" && pwd -P)"
    cur_lc="$(_ascii_lower "$cur_real")"
    if [[ "$cur_lc" != "$ROOT_LC" && "$cur_lc" != "$ROOT_LC/"* ]]; then
      break
    fi
    cur="$parent"
  done
  if [[ ! -f "$dir_real/pyvenv.cfg" || -L "$dir_real/pyvenv.cfg" ]]; then
    echo "ERROR: Refusing in-repo $label with missing or symlinked pyvenv.cfg: $dir_real" >&2
    exit 1
  fi
  if [[ -L "$trimmed/bin" || -L "$dir_real/bin" || ! -d "$dir_real/bin" ]]; then
    echo "ERROR: Refusing in-repo $label with missing or symlinked bin/ directory: $dir_real" >&2
    exit 1
  fi
  rel_lc="${dir_lc#"$ROOT_LC/"}"
  if _has_tracked_prefix_icase "$rel_lc"; then
    echo "ERROR: Refusing git-tracked in-repo $label: $rel_lc" >&2
    exit 1
  fi
}

# Select Python securely (fail-closed on any untrusted in-repo VIRTUAL_ENV, .venv, or PATH interpreter):
if [[ "$IN_CI" -eq 1 ]]; then
  if [[ -n "$(find "$ROOT_DIR" -mindepth 1 -maxdepth 1 -iname '.venv')" ]]; then
    echo "ERROR: In-repo .venv is forbidden in CI environments." >&2
    exit 1
  fi
  PYTHON="$(command -v python3 || true)"
elif [[ -n "${VIRTUAL_ENV:-}" ]]; then
  if [[ -d "${VIRTUAL_ENV}" ]]; then
    _validate_in_repo_venv_dir "${VIRTUAL_ENV}" "VIRTUAL_ENV"
    if [[ -x "${VIRTUAL_ENV}/bin/python" ]]; then
      PYTHON="${VIRTUAL_ENV}/bin/python"
    else
      echo "ERROR: VIRTUAL_ENV is missing executable bin/python: ${VIRTUAL_ENV}" >&2
      exit 1
    fi
  else
    echo "ERROR: VIRTUAL_ENV points to a nonexistent directory: ${VIRTUAL_ENV}" >&2
    exit 1
  fi
elif [[ -L "$ROOT_DIR/.venv" ]]; then
  echo "ERROR: Refusing symlinked in-repo .venv: $ROOT_DIR/.venv" >&2
  exit 1
elif [[ -e "$ROOT_DIR/.venv" ]]; then
  _validate_in_repo_venv_dir "$ROOT_DIR/.venv" ".venv"
  if [[ -x "$ROOT_DIR/.venv/bin/python" ]]; then
    PYTHON="$ROOT_DIR/.venv/bin/python"
  else
    echo "ERROR: In-repo .venv is missing executable bin/python." >&2
    exit 1
  fi
else
  PYTHON="$(command -v python3 || true)"
fi

if [[ -z "${PYTHON:-}" || ! -x "$PYTHON" ]]; then
  echo "ERROR: No executable python3 interpreter found." >&2
  exit 1
fi

# Post-selection verification across ALL branches (preserving un-dereferenced paths to catch symlinks):
py_bin_dir="$(dirname "$PYTHON")"
while [[ "$py_bin_dir" == */ && "$py_bin_dir" != "/" ]]; do
  py_bin_dir="${py_bin_dir%/}"
done
py_bin_real="$(cd "$py_bin_dir" && pwd -P)"
py_bin_lc="$(_ascii_lower "$py_bin_real")"
py_parent_raw="$(dirname "$py_bin_dir")"
py_parent_lc=""
if [[ -d "$py_parent_raw" ]]; then
  py_parent_real="$(cd "$py_parent_raw" && pwd -P)"
  py_parent_lc="$(_ascii_lower "$py_parent_real")"
fi
if [[ "$py_bin_lc" == "$ROOT_LC" || "$py_bin_lc" == "$ROOT_LC/"* || "$py_parent_lc" == "$ROOT_LC" || "$py_parent_lc" == "$ROOT_LC/"* ]]; then
  if [[ "$IN_CI" -eq 1 ]]; then
    echo "ERROR: Refusing Python interpreter inside repository in CI: $PYTHON" >&2
    exit 1
  fi
  if [[ -L "$py_bin_dir" ]]; then
    echo "ERROR: Refusing symlinked Python bin/ directory: $py_bin_dir" >&2
    exit 1
  fi
  if [[ "$py_bin_lc" == "$ROOT_LC" || "$(basename "$py_bin_dir")" != "bin" || "$(basename "$py_bin_real")" != "bin" ]]; then
    echo "ERROR: Refusing in-repo Python outside a dedicated <venv>/bin/ directory: $PYTHON" >&2
    exit 1
  fi
  _validate_in_repo_venv_dir "$py_parent_raw" "selected Python environment"
fi

echo "Using Python: $PYTHON"

# Reject symlinks or stray top-level .py/.lean files directly under audits/ (case-insensitive, SIGPIPE-free)
audits_symlinks="$(find "$ROOT_DIR/audits" -type l)"
if [[ -n "$audits_symlinks" ]]; then
  echo "ERROR: Symlinks are forbidden anywhere under audits/." >&2
  printf '%s\n' "$audits_symlinks" >&2
  exit 1
fi
stray_audits="$(find "$ROOT_DIR/audits" -maxdepth 1 \( -iname '*.py' -o -iname '*.lean' \))"
if [[ -n "$stray_audits" ]]; then
  echo "ERROR: Stray top-level .py or .lean files under audits/ are forbidden (use audits/<suite>/)." >&2
  printf '%s\n' "$stray_audits" >&2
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
PYTHONSAFEPATH=1 "$PYTHON" "$ROOT_DIR/audits/02-sec51-clock-bound-hardy/clock_domain_audit.py"
PYTHONSAFEPATH=1 "$PYTHON" "$ROOT_DIR/audits/03-symbolic-checks/symbolic_checks.py"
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
