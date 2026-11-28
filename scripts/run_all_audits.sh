#!/usr/bin/env bash
set -euo pipefail

unset CDPATH || true
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ROOT_REAL="$(cd "$ROOT_DIR" && pwd -P)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONNOUSERSITE=1
unset PYTHONPATH PYTHONSTARTUP PYTHONUSERBASE PYTHONHOME PYTHONPLATLIBDIR PYTHONINSPECT PYTHONSAFEPATH PYTHONPYCACHEPREFIX PYTHONOPTIMIZE PYTHONBREAKPOINT PYTHON_FROZEN_MODULES PYTHONPROFILEIMPORTTIME PYTHONEXECUTABLE __PYVENV_LAUNCHER__ PYTHONWARNINGS PYTHONINTMAXSTRDIGITS PYTHONCASEOK PYTHONHASHSEED BASH_ENV ENV PYTEST_ADDOPTS PYTEST_PLUGINS ELAN LEAN LAKE || true
for _env_var in $(compgen -v LAKE_ || true) $(compgen -v LEAN_ || true) $(compgen -v ELAN_ || true) $(compgen -v GIT_ || true); do
  unset "$_env_var" || true
done
unset _env_var || true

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
  [[ -e "$ROOT_REAL/.git" ]] || return 1
  git -C "$ROOT_REAL" ls-files -z >/dev/null
  local p p_lc
  while IFS= read -r -d '' p; do
    p_lc="$(_ascii_lower "$p")"
    if [[ "$p_lc" == "$prefix_lc" || "$p_lc" == "$prefix_lc/"* ]]; then
      return 0
    fi
  done < <(git -C "$ROOT_REAL" ls-files -z)
  return 1
}

# Fail closed if any virtual environment, bytecode cache, compiled extension, pyvenv.cfg,
# .pth, or sitecustomize/usercustomize file is git-tracked at ANY depth or casing
# (NUL-delimited ls-files -z eliminates Git C-quoting).
if [[ -e "$ROOT_REAL/.git" ]]; then
  git -C "$ROOT_REAL" ls-files -z >/dev/null
  tracked_bad=()
  while IFS= read -r -d '' p; do
    p_lc="$(_ascii_lower "$p")"
    rem="$p_lc"
    bad=0
    while :; do
      seg="${rem%%/*}"
      case "$seg" in
        .venv|__pycache__|pyvenv.cfg|sitecustomize|sitecustomize.py|usercustomize|usercustomize.py) bad=1 ;;
      esac
      if [[ "$rem" != */* ]]; then
        case "$seg" in
          *.pth|*.pyc|*.pyo|*.so|*.pyd|*.dylib|*.dll) bad=1 ;;
        esac
        break
      fi
      rem="${rem#*/}"
    done
    if [[ "$bad" -eq 1 ]]; then
      tracked_bad+=("$p")
    fi
  done < <(git -C "$ROOT_REAL" ls-files -z)
  if [[ "${#tracked_bad[@]}" -gt 0 ]]; then
    echo "ERROR: Git-tracked virtual environment, bytecode/extension, pyvenv.cfg, .pth, or sitecustomize/usercustomize files are forbidden:" >&2
    printf '%s\n' "${tracked_bad[@]}" >&2
    exit 1
  fi
fi

IN_CI=0
if [[ "${CI:-}" == "true" || "${CI:-}" == "1" || "${GITHUB_ACTIONS:-}" == "true" ]]; then
  IN_CI=1
fi

WALK_TOUCHED_REPO=0
WALK_DIR_REAL=""
WALK_DIR_LC=""

# Resolve a directory path using exact POSIX namei() physical semantics (pure bash 3.2, zero globbing/IFS hacks):
# - Never uses logical `cd "$cur/.."` (which desyncs from OS kernel symlink/.. resolution).
# - Chases EVERY symlink hop (bounded to 40 hops), catching symlinks that bounce into the repository and back out.
# - Rejects any symlink component residing strictly inside the repository (even if its target points outside).
# - Rejects any path stepping into a child of the repository in CI environments.
# - Permits symlinks strictly outside the repository (such as `/tmp` or a symlinked checkout root) and
#   legitimate relative sibling traversals like `../sibling-venv` from a symlinked checkout root.
_walk_posix_dir_stream() {
  local start_phys="$1"
  local init_rem="$2"
  local label="$3"
  local raw_display="$4"
  local check_ci_enter="$5" # 1 when walking target path segments, 0 when normalizing $PWD prefix

  local cur_phys="$start_phys"
  local rem="$init_rem"
  local sym_hops=0
  local seg=""
  local next=""
  local cur_lc=""
  local target=""

  while [[ -n "$rem" ]]; do
    if [[ "$rem" == */* ]]; then
      seg="${rem%%/*}"
      rem="${rem#*/}"
    else
      seg="$rem"
      rem=""
    fi
    if [[ -z "$seg" || "$seg" == "." ]]; then
      continue
    fi
    if [[ "$seg" == ".." ]]; then
      if [[ ! -d "$cur_phys/.." ]]; then
        echo "ERROR: $label directory does not exist: $raw_display" >&2
        exit 1
      fi
      cur_phys="$(cd -P -- "$cur_phys/.." && pwd -P)"
      continue
    fi
    cur_lc="$(_ascii_lower "$cur_phys")"
    if [[ "$cur_phys" == "/" ]]; then
      next="/$seg"
    else
      next="$cur_phys/$seg"
    fi
    if [[ "$cur_lc" == "$ROOT_LC" || "$cur_lc" == "$ROOT_LC/"* ]]; then
      if [[ "$check_ci_enter" -eq 1 ]]; then
        WALK_TOUCHED_REPO=1
        if [[ "$IN_CI" -eq 1 ]]; then
          echo "ERROR: Refusing $label path traversing repository in CI: $raw_display (at $next)" >&2
          exit 1
        fi
      fi
      if [[ -L "$next" ]]; then
        echo "ERROR: Refusing symlinked in-repo $label component: $next" >&2
        exit 1
      fi
    fi
    if [[ -L "$next" ]]; then
      sym_hops=$((sym_hops + 1))
      if [[ "$sym_hops" -gt 40 ]]; then
        echo "ERROR: Excessive symlink hops resolving $label directory: $raw_display" >&2
        exit 1
      fi
      target="$(readlink "$next")"
      if [[ -z "$target" ]]; then
        echo "ERROR: Failed to readlink $label component: $next" >&2
        exit 1
      fi
      if [[ "$target" == /* ]]; then
        cur_phys="/"
        rem="${target#/}${rem:+/$rem}"
      else
        rem="${target}${rem:+/$rem}"
      fi
      continue
    fi
    if [[ ! -d "$next" ]]; then
      echo "ERROR: $label directory does not exist: $raw_display" >&2
      exit 1
    fi
    cur_phys="$next"
  done

  WALK_DIR_REAL="$(cd -P -- "$cur_phys" && pwd -P)"
  WALK_DIR_LC="$(_ascii_lower "$WALK_DIR_REAL")"
}

_walk_and_check_dir() {
  local raw_dir="$1"
  local label="$2"
  WALK_TOUCHED_REPO=0
  WALK_DIR_REAL=""
  WALK_DIR_LC=""

  if [[ -z "$raw_dir" ]]; then
    echo "ERROR: Empty $label directory path." >&2
    exit 1
  fi

  if [[ "$raw_dir" == /* ]]; then
    _walk_posix_dir_stream "/" "${raw_dir#/}" "$label" "$raw_dir" 1
  else
    # Normalize $PWD physically via POSIX namei(), rejecting any in-repo symlink in $PWD (including bounce hops)
    _walk_posix_dir_stream "/" "${PWD#/}" "working directory for $label" "$PWD" 0
    local pwd_phys="$WALK_DIR_REAL"
    WALK_TOUCHED_REPO=0
    _walk_posix_dir_stream "$pwd_phys" "$raw_dir" "$label" "$raw_dir" 1
  fi
}

_validate_in_repo_venv_dir() {
  local raw_dir="$1"
  local label="$2"
  _walk_and_check_dir "$raw_dir" "$label"
  local dir_real="$WALK_DIR_REAL"
  local dir_lc="$WALK_DIR_LC"
  local sub rel_lc venv_lib_links venv_lib64_links lib64_target venv_local_links

  if [[ "$dir_lc" != "$ROOT_LC" && "$dir_lc" != "$ROOT_LC/"* ]]; then
    if [[ "$WALK_TOUCHED_REPO" -eq 1 ]]; then
      echo "ERROR: Refusing $label path traversing through repository: $raw_dir" >&2
      exit 1
    fi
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
  if [[ ! -f "$dir_real/pyvenv.cfg" || -L "$dir_real/pyvenv.cfg" ]]; then
    echo "ERROR: Refusing in-repo $label with missing or symlinked pyvenv.cfg: $dir_real" >&2
    exit 1
  fi
  if [[ -L "$dir_real/bin" || ! -d "$dir_real/bin" ]]; then
    echo "ERROR: Refusing in-repo $label with missing or symlinked bin/ directory: $dir_real" >&2
    exit 1
  fi
  if [[ -L "$dir_real/lib" ]]; then
    echo "ERROR: Refusing in-repo $label with symlinked lib/ directory: $dir_real/lib" >&2
    exit 1
  fi
  if [[ -d "$dir_real/lib" ]]; then
    venv_lib_links="$(find "$dir_real/lib" -mindepth 1 -maxdepth 2 -type l)"
    if [[ -n "$venv_lib_links" ]]; then
      echo "ERROR: Refusing in-repo $label with symlinked lib/python*/site-packages component:" >&2
      printf '%s\n' "$venv_lib_links" >&2
      exit 1
    fi
  fi
  if [[ -L "$dir_real/lib64" ]]; then
    lib64_target="$(readlink "$dir_real/lib64")"
    if [[ "$lib64_target" != "lib" && "$lib64_target" != "./lib" ]]; then
      echo "ERROR: Refusing in-repo $label with untrusted lib64 symlink target: $dir_real/lib64 -> $lib64_target" >&2
      exit 1
    fi
  elif [[ -d "$dir_real/lib64" ]]; then
    venv_lib64_links="$(find "$dir_real/lib64" -mindepth 1 -maxdepth 2 -type l)"
    if [[ -n "$venv_lib64_links" ]]; then
      echo "ERROR: Refusing in-repo $label with symlinked lib64/python*/site-packages component:" >&2
      printf '%s\n' "$venv_lib64_links" >&2
      exit 1
    fi
  fi
  if [[ -L "$dir_real/include" ]]; then
    echo "ERROR: Refusing in-repo $label with symlinked include/ directory: $dir_real/include" >&2
    exit 1
  fi
  if [[ -L "$dir_real/local" ]]; then
    echo "ERROR: Refusing in-repo $label with symlinked local/ directory: $dir_real/local" >&2
    exit 1
  fi
  if [[ -d "$dir_real/local" ]]; then
    local local_link local_base local_target
    while IFS= read -r local_link; do
      [[ -z "$local_link" ]] && continue
      local_target="$(readlink "$local_link")"
      local_base="${local_link#"$dir_real/local/"}"
      if [[ "$local_link" == "$dir_real/local/"* && "$local_base" != */* && ( "$local_base" == "lib" || "$local_base" == "bin" || "$local_base" == "include" ) && "$local_target" == "../$local_base" ]]; then
        continue
      fi
      echo "ERROR: Refusing in-repo $label with untrusted local/ symlink: $local_link -> $local_target" >&2
      exit 1
    done < <(find "$dir_real/local" -mindepth 1 -maxdepth 3 -type l)
  fi
  rel_lc="${dir_lc#"$ROOT_LC/"}"
  if _has_tracked_prefix_icase "$rel_lc"; then
    echo "ERROR: Refusing git-tracked in-repo $label: $rel_lc" >&2
    exit 1
  fi
}

# Select Python securely (fail-closed on any untrusted in-repo VIRTUAL_ENV, .venv, or PATH interpreter):
if [[ "$IN_CI" -eq 1 ]]; then
  if [[ -n "$(find "$ROOT_REAL" -mindepth 1 -maxdepth 1 -iname '.venv')" ]]; then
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
elif [[ -L "$ROOT_REAL/.venv" ]]; then
  echo "ERROR: Refusing symlinked in-repo .venv: $ROOT_REAL/.venv" >&2
  exit 1
elif [[ -e "$ROOT_REAL/.venv" ]]; then
  _validate_in_repo_venv_dir "$ROOT_REAL/.venv" ".venv"
  if [[ -x "$ROOT_REAL/.venv/bin/python" ]]; then
    PYTHON="$ROOT_REAL/.venv/bin/python"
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

# Post-selection verification across ALL branches:
# 1. Walk ALL ancestors of dirname("$PYTHON") to catch multi-segment/trailing-dot/.. in-repo symlinks & CI paths.
# 2. Follow EVERY symlink hop of "$PYTHON" itself (pure-bash readlink loop, never executing $PYTHON first).
py_bin_dir="$(dirname "$PYTHON")"
_walk_and_check_dir "$py_bin_dir" "selected Python directory"
py_bin_real="$WALK_DIR_REAL"
py_bin_lc="$WALK_DIR_LC"
in_repo_venv_ok=0

if [[ "$WALK_TOUCHED_REPO" -eq 1 || "$py_bin_lc" == "$ROOT_LC" || "$py_bin_lc" == "$ROOT_LC/"* ]]; then
  if [[ "$IN_CI" -eq 1 ]]; then
    echo "ERROR: Refusing Python interpreter inside repository in CI: $PYTHON" >&2
    exit 1
  fi
  if [[ "$py_bin_lc" != "$ROOT_LC" && "$py_bin_lc" != "$ROOT_LC/"* ]]; then
    echo "ERROR: Refusing Python path traversing through repository: $PYTHON" >&2
    exit 1
  fi
  if [[ "$py_bin_lc" == "$ROOT_LC" || "$(basename "$py_bin_real")" != "bin" ]]; then
    echo "ERROR: Refusing in-repo Python outside a dedicated <venv>/bin/ directory: $PYTHON" >&2
    exit 1
  fi
  _validate_in_repo_venv_dir "$(dirname "$py_bin_real")" "selected Python environment"
  in_repo_venv_ok=1
fi

cur_py="$PYTHON"
hop=0
while [[ "$hop" -lt 40 ]]; do
  cur_py_dir="$(dirname "$cur_py")"
  cur_py_base="$(basename "$cur_py")"
  _walk_and_check_dir "$cur_py_dir" "selected Python executable target"
  cur_dir_real="$WALK_DIR_REAL"
  cur_dir_lc="$WALK_DIR_LC"
  if [[ "$WALK_TOUCHED_REPO" -eq 1 || "$cur_dir_lc" == "$ROOT_LC" || "$cur_dir_lc" == "$ROOT_LC/"* ]]; then
    if [[ "$IN_CI" -eq 1 ]]; then
      echo "ERROR: Refusing Python executable resolving inside repository in CI: $PYTHON (hop: $cur_py)" >&2
      exit 1
    fi
    if [[ "$in_repo_venv_ok" -ne 1 || "$cur_dir_lc" != "$py_bin_lc" ]]; then
      echo "ERROR: Refusing Python executable symlink/target inside repository: $PYTHON (hop: $cur_py)" >&2
      exit 1
    fi
  fi
  cur_py_norm="$cur_dir_real/$cur_py_base"
  if [[ ! -L "$cur_py_norm" ]]; then
    break
  fi
  link_target="$(readlink "$cur_py_norm")"
  if [[ -z "$link_target" ]]; then
    echo "ERROR: Failed to readlink Python executable: $cur_py_norm" >&2
    exit 1
  fi
  if [[ "$link_target" == /* ]]; then
    cur_py="$link_target"
  else
    cur_py="$cur_dir_real/$link_target"
  fi
  hop=$((hop + 1))
done
if [[ -L "$cur_py_norm" ]]; then
  echo "ERROR: Excessive symlink hops resolving Python executable: $PYTHON" >&2
  exit 1
fi
if [[ ! -f "$cur_py_norm" || ! -x "$cur_py_norm" ]]; then
  echo "ERROR: Resolved Python executable is not a regular executable file: $cur_py_norm" >&2
  exit 1
fi

echo "Using Python: $PYTHON"

# Fail closed BEFORE executing ANY Python script if symlinks, stray files, bytecode caches,
# compiled extensions, .pth, pyvenv.cfg, or sitecustomize/usercustomize exist under code/audit dirs or repo root.
audits_symlinks="$(find "$ROOT_REAL/audits" "$ROOT_REAL/scripts" -type l)"
if [[ -n "$audits_symlinks" ]]; then
  echo "ERROR: Symlinks are forbidden anywhere under audits/ or scripts/." >&2
  printf '%s\n' "$audits_symlinks" >&2
  exit 1
fi
stray_audits="$(find "$ROOT_REAL/audits" -maxdepth 1 \( -iname '*.py' -o -iname '*.lean' \))"
if [[ -n "$stray_audits" ]]; then
  echo "ERROR: Stray top-level .py or .lean files under audits/ are forbidden (use audits/<suite>/)." >&2
  printf '%s\n' "$stray_audits" >&2
  exit 1
fi
bytecode_bad="$(find "$ROOT_REAL/audits" "$ROOT_REAL/scripts" "$ROOT_REAL/campaigns" "$ROOT_REAL/site_src" "$ROOT_REAL/protocol" \( -iname '__pycache__' -o -iname '*.pyc' -o -iname '*.pyo' -o -iname '*.so' -o -iname '*.pyd' -o -iname '*.dylib' -o -iname '*.dll' -o -iname '*.pth' -o -iname 'sitecustomize' -o -iname 'sitecustomize.py' -o -iname 'usercustomize' -o -iname 'usercustomize.py' -o -iname 'pyvenv.cfg' \))"
root_bytecode_bad="$(find "$ROOT_REAL" -mindepth 1 -maxdepth 1 \( -iname '__pycache__' -o -iname '*.pyc' -o -iname '*.pyo' -o -iname '*.so' -o -iname '*.pyd' -o -iname '*.dylib' -o -iname '*.dll' -o -iname '*.pth' -o -iname 'sitecustomize' -o -iname 'sitecustomize.py' -o -iname 'usercustomize' -o -iname 'usercustomize.py' -o -iname 'pyvenv.cfg' \))"
if [[ -n "$bytecode_bad" || -n "$root_bytecode_bad" ]]; then
  echo "ERROR: Pre-existing Python bytecode (__pycache__, *.pyc/*.pyo), compiled extensions (*.so/*.pyd/*.dylib/*.dll), .pth, pyvenv.cfg, or sitecustomize/usercustomize files are forbidden (run with PYTHONDONTWRITEBYTECODE=1 and remove them before auditing):" >&2
  [[ -n "$bytecode_bad" ]] && printf '%s\n' "$bytecode_bad" >&2
  [[ -n "$root_bytecode_bad" ]] && printf '%s\n' "$root_bytecode_bad" >&2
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
echo "3. Discovering & Executing ALL Python Pytest Suites + Summary Audits"
echo "========================================================================"
"$PYTHON" "$ROOT_DIR/scripts/run_pytest_witnesses.py"
PYTHONSAFEPATH=1 "$PYTHON" -B -s "$ROOT_DIR/audits/02-sec51-clock-bound-hardy/clock_domain_audit.py"
PYTHONSAFEPATH=1 "$PYTHON" -B -s "$ROOT_DIR/audits/03-symbolic-checks/symbolic_checks.py"

echo ""
echo "========================================================================"
echo "4. Rebuilding Clean Static Site (site/) & Checking Artifacts"
echo "========================================================================"
"$PYTHON" "$ROOT_DIR/scripts/build_site.py"
for f in \
  site/index.html \
  site/join.txt \
  site/robots.txt \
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
