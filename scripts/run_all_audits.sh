#!/bin/bash -p
if [[ $- != *p* ]]; then
  /bin/bash -p -- "${BASH_SOURCE[0]}" "$@"
else
set -euo pipefail
IFS=$' \t\n'
unset GLOBIGNORE CDPATH || true

MODE="full"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --metadata-only)
      if [[ "$MODE" != "full" && "$MODE" != "metadata-only" ]]; then
        echo "ERROR: Conflicting mode flags (choose at most one of --metadata-only or --python-only)." >&2
        exit 1
      fi
      MODE="metadata-only"
      shift
      ;;
    --python-only)
      if [[ "$MODE" != "full" && "$MODE" != "python-only" ]]; then
        echo "ERROR: Conflicting mode flags (choose at most one of --metadata-only or --python-only)." >&2
        exit 1
      fi
      MODE="python-only"
      shift
      ;;
    -h|--help)
      echo "Usage: ./scripts/run_all_audits.sh [--metadata-only | --python-only]"
      echo "  (default)        Run full Layer 1 verification: claims + Lean 4 + Python pytest + deterministic site build/check"
      echo "  --metadata-only  Fast local Route B check: claims validator + deterministic site build/check (no Lean/pytest)"
      echo "  --python-only    Fast local Python Route A check: claims validator + Python pytest + site build/check (no Lean)"
      exit 0
      ;;
    *)
      echo "ERROR: Unknown argument: $1 (supported: --metadata-only, --python-only, --help)" >&2
      exit 1
      ;;
  esac
done

_self_src="${BASH_SOURCE[0]}"
_self_dir="${_self_src%/*}"
if [[ "$_self_dir" == "$_self_src" ]]; then
  _self_dir="."
fi
ROOT_DIR="$(cd -- "$_self_dir/.." && pwd)"
ROOT_REAL="$(cd -P -- "$ROOT_DIR" && pwd -P)"
unset _self_src _self_dir || true
if [[ -L "$ROOT_REAL/.git" ]]; then
  echo "ERROR: Symlinked .git is forbidden." >&2
  exit 1
fi

unset BASH_ENV ENV __PYVENV_LAUNCHER__ ELAN LEAN LAKE || true
for _env_prefix in PYTHON PYTEST LAKE_ LEAN_ ELAN_ GIT_ LD_ DYLD_; do
  while IFS= read -r _env_var; do
    [[ -n "$_env_var" ]] && unset "$_env_var" || true
  done < <(compgen -v "$_env_prefix" || true)
done
unset _env_prefix _env_var || true

export PYTHONDONTWRITEBYTECODE=1
export PYTHONNOUSERSITE=1
export PYTHONSAFEPATH=1

_ascii_lower() {
  printf '%s' "$1" | LC_ALL=C command -p tr 'A-Z' 'a-z'
}

ROOT_LC="$(_ascii_lower "$ROOT_REAL")"

# Sanitize PATH: strip empty segments (:: / leading / trailing :), relative paths, and any path inside the repository
_clean_path=""
_raw_path="${PATH:-}"
while :; do
  if [[ "$_raw_path" == *:* ]]; then
    _pseg="${_raw_path%%:*}"
    _raw_path="${_raw_path#*:}"
    _more=1
  else
    _pseg="$_raw_path"
    _raw_path=""
    _more=0
  fi
  if [[ "$_pseg" == /* ]]; then
    _pseg_phys="$_pseg"
    if [[ -d "$_pseg" ]]; then
      _pseg_phys="$(cd -P -- "$_pseg" 2>/dev/null && pwd -P || printf '%s' "$_pseg")"
    fi
    _pseg_lc="$(_ascii_lower "$_pseg_phys")"
    if [[ "$_pseg_lc" != "$ROOT_LC" && "$_pseg_lc" != "$ROOT_LC/"* ]]; then
      _clean_path="${_clean_path:+${_clean_path}:}${_pseg}"
    fi
  fi
  [[ "$_more" -eq 0 ]] && break
done
if [[ -z "$_clean_path" ]]; then
  _clean_path="$(command -p getconf PATH 2>/dev/null || printf '%s' '/usr/bin:/bin')"
fi
if [[ -z "$_clean_path" || "$_clean_path" != /* ]]; then
  echo "ERROR: Sanitized PATH is empty or non-absolute." >&2
  exit 1
fi
export PATH="$_clean_path"
unset _clean_path _raw_path _pseg _pseg_phys _pseg_lc _more || true

# Ensure elan/lake is on PATH if installed in standard external location
if [[ "${HOME:-}" == /* && -d "${HOME}/.elan/bin" ]]; then
  _elan_phys="$(cd -P -- "${HOME}/.elan/bin" 2>/dev/null && pwd -P || printf '%s' "${HOME}/.elan/bin")"
  _elan_lc="$(_ascii_lower "$_elan_phys")"
  if [[ "$_elan_phys" == /* && "$_elan_phys" != *:* && "$_elan_lc" != "$ROOT_LC" && "$_elan_lc" != "$ROOT_LC/"* ]]; then
    export PATH="${_elan_phys}${PATH:+:${PATH}}"
  fi
  unset _elan_phys _elan_lc || true
fi

_has_tracked_prefix_icase() {
  local prefix_lc="$1"
  [[ -e "$ROOT_REAL/.git" ]] || return 1
  command git -C "$ROOT_REAL" ls-files -z >/dev/null
  local p p_lc
  while IFS= read -r -d '' p; do
    p_lc="$(_ascii_lower "$p")"
    if [[ "$p_lc" == "$prefix_lc" || "$p_lc" == "$prefix_lc/"* ]]; then
      return 0
    fi
  done < <(command git -C "$ROOT_REAL" ls-files -z)
  return 1
}

# Fail closed if any virtual environment, bytecode cache, compiled extension, pyvenv.cfg,
# .pth, sitecustomize/usercustomize, .gitattributes/.gitmodules, gitlink/symlink, or Cloudflare
# server-side function/worker/redirect file is git-tracked at ANY depth or casing.
if [[ -e "$ROOT_REAL/.git" ]]; then
  command git -C "$ROOT_REAL" ls-files -s -z >/dev/null
  tracked_bad=()
  while IFS= read -r -d '' rec; do
    mode="${rec%% *}"
    p="${rec#*$'\t'}"
    if [[ "$mode" == "160000" || "$mode" == "120000" ]]; then
      tracked_bad+=("$p (mode $mode)")
      continue
    fi
    p_lc="$(_ascii_lower "$p")"
    rem="$p_lc"
    bad=0
    while :; do
      seg="${rem%%/*}"
      case "$seg" in
        functions|_worker.js|_redirects|wrangler.toml|wrangler.json|wrangler.jsonc)
          tracked_bad+=("$p (disallowed Cloudflare server-side/routing file)")
          bad=0
          break
          ;;
        .venv|__pycache__|pyvenv.cfg|sitecustomize|sitecustomize.py|usercustomize|usercustomize.py|.gitattributes|.gitmodules) bad=1 ;;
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
  done < <(command git -C "$ROOT_REAL" ls-files -s -z)
  if [[ "${#tracked_bad[@]}" -gt 0 ]]; then
    echo "ERROR: Forbidden git-tracked files detected (venv/bytecode/extension/hook/.gitattributes/.gitmodules/symlink/submodule/Cloudflare worker):" >&2
    printf '%s\n' "${tracked_bad[@]}" >&2
    exit 1
  fi
fi

# Reject Cloudflare server-side Functions/Worker/Redirects/Wrangler configs anywhere in the repository (even when untracked)
cf_bad="$(command find "$ROOT_REAL" \( -name '.git' -o -name '.venv' -o -name '.lake' \) -prune -o \( -iname 'functions' -o -iname '_worker.js' -o -iname '_redirects' -o -iname 'wrangler.toml' -o -iname 'wrangler.json' -o -iname 'wrangler.jsonc' \) -print)"
if [[ -n "$cf_bad" ]]; then
  echo "ERROR: Disallowed Cloudflare Pages Functions/Worker/Redirects/Wrangler config found:" >&2
  printf '%s\n' "$cf_bad" >&2
  exit 1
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
      cur_lc="$(_ascii_lower "$cur_phys")"
      if [[ "$check_ci_enter" -eq 1 && ( "$cur_lc" == "$ROOT_LC" || "$cur_lc" == "$ROOT_LC/"* ) ]]; then
        WALK_TOUCHED_REPO=1
        if [[ "$IN_CI" -eq 1 ]]; then
          echo "ERROR: Refusing $label path traversing repository in CI: $raw_display (at $cur_phys/..)" >&2
          exit 1
        fi
      fi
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
      target="$(command readlink "$next")"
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
  for sub in audits scripts campaigns schemas site site_src protocol .github .git; do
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
    venv_lib_links="$(command find "$dir_real/lib" -mindepth 1 -maxdepth 2 -type l)"
    if [[ -n "$venv_lib_links" ]]; then
      echo "ERROR: Refusing in-repo $label with symlinked lib/python*/site-packages component:" >&2
      printf '%s\n' "$venv_lib_links" >&2
      exit 1
    fi
  fi
  if [[ -L "$dir_real/lib64" ]]; then
    lib64_target="$(command readlink "$dir_real/lib64")"
    if [[ "$lib64_target" != "lib" && "$lib64_target" != "./lib" ]]; then
      echo "ERROR: Refusing in-repo $label with untrusted lib64 symlink target: $dir_real/lib64 -> $lib64_target" >&2
      exit 1
    fi
  elif [[ -d "$dir_real/lib64" ]]; then
    venv_lib64_links="$(command find "$dir_real/lib64" -mindepth 1 -maxdepth 2 -type l)"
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
    while IFS= read -r -d '' local_link; do
      [[ -z "$local_link" ]] && continue
      local_target="$(command readlink "$local_link")"
      local_base="${local_link#"$dir_real/local/"}"
      if [[ "$local_link" == "$dir_real/local/"* && "$local_base" != */* && ( "$local_base" == "lib" || "$local_base" == "bin" || "$local_base" == "include" ) && "$local_target" == "../$local_base" ]]; then
        continue
      fi
      echo "ERROR: Refusing in-repo $label with untrusted local/ symlink: $local_link -> $local_target" >&2
      exit 1
    done < <(command find "$dir_real/local" -mindepth 1 -maxdepth 3 -type l -print0)
  fi
  rel_lc="${dir_lc#"$ROOT_LC/"}"
  if _has_tracked_prefix_icase "$rel_lc"; then
    echo "ERROR: Refusing git-tracked in-repo $label: $rel_lc" >&2
    exit 1
  fi
}

# Select Python securely (fail-closed on any untrusted in-repo VIRTUAL_ENV, .venv, or PATH interpreter):
if [[ "$IN_CI" -eq 1 ]]; then
  if [[ -n "$(command find "$ROOT_REAL" -mindepth 1 -maxdepth 1 -iname '.venv')" ]]; then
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
py_bin_dir="$(command dirname -- "$PYTHON")"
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
  if [[ "$py_bin_lc" == "$ROOT_LC" || "$(command basename -- "$py_bin_real")" != "bin" ]]; then
    echo "ERROR: Refusing in-repo Python outside a dedicated <venv>/bin/ directory: $PYTHON" >&2
    exit 1
  fi
  _validate_in_repo_venv_dir "$(command dirname -- "$py_bin_real")" "selected Python environment"
  in_repo_venv_ok=1
fi

cur_py="$PYTHON"
hop=0
while [[ "$hop" -lt 40 ]]; do
  cur_py_dir="$(command dirname -- "$cur_py")"
  cur_py_base="$(command basename -- "$cur_py")"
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
  link_target="$(command readlink "$cur_py_norm")"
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
audits_symlinks="$(command find "$ROOT_REAL/audits" "$ROOT_REAL/scripts" -type l)"
if [[ -n "$audits_symlinks" ]]; then
  echo "ERROR: Symlinks are forbidden anywhere under audits/ or scripts/." >&2
  printf '%s\n' "$audits_symlinks" >&2
  exit 1
fi
stray_audits="$(command find "$ROOT_REAL/audits" -maxdepth 1 \( -iname '*.py' -o -iname '*.lean' \))"
if [[ -n "$stray_audits" ]]; then
  echo "ERROR: Stray top-level .py or .lean files under audits/ are forbidden (use audits/<suite>/)." >&2
  printf '%s\n' "$stray_audits" >&2
  exit 1
fi
bytecode_bad="$(command find "$ROOT_REAL/audits" "$ROOT_REAL/scripts" "$ROOT_REAL/campaigns" "$ROOT_REAL/site_src" "$ROOT_REAL/protocol" \( -iname '__pycache__' -o -iname '*.pyc' -o -iname '*.pyo' -o -iname '*.so' -o -iname '*.pyd' -o -iname '*.dylib' -o -iname '*.dll' -o -iname '*.pth' -o -iname 'sitecustomize' -o -iname 'sitecustomize.py' -o -iname 'usercustomize' -o -iname 'usercustomize.py' -o -iname 'pyvenv.cfg' \))"
root_bytecode_bad="$(command find "$ROOT_REAL" -mindepth 1 -maxdepth 1 \( -iname '__pycache__' -o -iname '*.pyc' -o -iname '*.pyo' -o -iname '*.so' -o -iname '*.pyd' -o -iname '*.dylib' -o -iname '*.dll' -o -iname '*.pth' -o -iname 'sitecustomize' -o -iname 'sitecustomize.py' -o -iname 'usercustomize' -o -iname 'usercustomize.py' -o -iname 'pyvenv.cfg' \))"
if [[ -n "$bytecode_bad" || -n "$root_bytecode_bad" ]]; then
  echo "ERROR: Pre-existing Python bytecode (__pycache__, *.pyc/*.pyo), compiled extensions (*.so/*.pyd/*.dylib/*.dll), .pth, pyvenv.cfg, or sitecustomize/usercustomize files are forbidden (run with PYTHONDONTWRITEBYTECODE=1 and remove them before auditing):" >&2
  [[ -n "$bytecode_bad" ]] && printf '%s\n' "$bytecode_bad" >&2
  [[ -n "$root_bytecode_bad" ]] && printf '%s\n' "$root_bytecode_bad" >&2
  exit 1
fi

# Allowlist scripts/ entries strictly (prevents stdlib shadowing such as scripts/json.py; ignore untracked macOS .DS_Store)
scripts_bad=()
while IFS= read -r -d '' sp; do
  sbase="${sp#"$ROOT_REAL/scripts/"}"
  case "$sbase" in
    run_all_audits.sh|load_campaign.py|validate_claims.py|check_lean_policy.py|run_pytest_witnesses.py|build_site.py|triage_pr.py|preflight.py|.DS_Store) ;;
    *) scripts_bad+=("scripts/$sbase") ;;
  esac
done < <(command find "$ROOT_REAL/scripts" -mindepth 1 -print0)
if [[ "${#scripts_bad[@]}" -gt 0 ]]; then
  echo "ERROR: Unexpected file or subdirectory under scripts/ is forbidden:" >&2
  printf '%s\n' "${scripts_bad[@]}" >&2
  exit 1
fi

echo "========================================================================"
echo "1. Validating Campaign Claims, External Index, Tasks & Obstructions (mode: $MODE)"
echo "========================================================================"
PYTHONSAFEPATH=1 "$PYTHON" -P -B -s "$ROOT_REAL/scripts/validate_claims.py"

if [[ "$MODE" == "full" ]]; then
  echo ""
  echo "========================================================================"
  echo "2. Checking All Lean 4 Audits (Clean Build + Isolated Kernel Axiom Gate)"
  echo "========================================================================"
  PYTHONSAFEPATH=1 "$PYTHON" -P -B -s "$ROOT_REAL/scripts/check_lean_policy.py"
else
  echo ""
  echo "Skipping Step 2 (Lean 4 audits) under --${MODE} (CI always runs full checks)."
fi

if [[ "$MODE" == "full" || "$MODE" == "python-only" ]]; then
  echo ""
  echo "========================================================================"
  echo "3. Discovering & Executing ALL Python Pytest Suites + Summary Audits"
  echo "========================================================================"
  PYTHONSAFEPATH=1 "$PYTHON" -P -B -s "$ROOT_REAL/scripts/run_pytest_witnesses.py"
  PYTHONSAFEPATH=1 "$PYTHON" -P -B -s "$ROOT_REAL/audits/02-sec51-clock-bound-hardy/clock_domain_audit.py"
  PYTHONSAFEPATH=1 "$PYTHON" -P -B -s "$ROOT_REAL/audits/03-symbolic-checks/symbolic_checks.py"
else
  echo ""
  echo "Skipping Step 3 (Python pytest suites) under --${MODE} (CI always runs full checks)."
fi

echo ""
echo "========================================================================"
echo "4. Rebuilding Clean Static Site (site/) & Checking Artifacts"
echo "========================================================================"
PYTHONSAFEPATH=1 "$PYTHON" -P -B -s "$ROOT_REAL/scripts/build_site.py"
for f in \
  site/index.html \
  site/campaigns/index.html \
  site/tasks/index.html \
  site/external/index.html \
  site/notes/index.html \
  site/note/sec52/index.html \
  site/participate/index.html \
  site/404.html \
  site/join.txt \
  site/llms.txt \
  site/llms-full.txt \
  site/skill.md \
  site/feed.xml \
  site/sitemap.xml \
  site/robots.txt \
  site/CNAME \
  site/_headers \
  site/assets/favicon.svg \
  site/assets/theme-init.js \
  site/assets/styles.css \
  site/assets/app.js \
  site/api/overview.json \
  site/api/campaigns.json \
  site/api/claims.json \
  site/api/tasks.json \
  site/api/graveyard.json \
  site/api/obstructions.json \
  site/api/assumptions.json \
  site/api/junctions.json \
  site/api/revisions.json \
  site/api/changelog.json \
  site/api/questions.json \
  site/api/reservations.json \
  site/schemas/index.json \
  site/schemas/claim.schema.json \
  site/schemas/task.schema.json \
  site/schemas/obstruction.schema.json \
  site/schemas/siphon.schema.json \
  site/schemas/audit.schema.json \
  site/schemas/assumption.schema.json \
  site/schemas/junction.schema.json \
  site/schemas/revision.schema.json \
  site/schemas/changelog.schema.json \
  site/schemas/question.schema.json; do
  [[ -s "$ROOT_REAL/$f" && ! -L "$ROOT_REAL/$f" ]] || { echo "Missing, empty, or symlinked build output: $f" >&2; exit 1; }
done
PYTHONSAFEPATH=1 "$PYTHON" -P -B -s - "$ROOT_REAL" <<'EOF'
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

root = Path(sys.argv[1]).resolve()
site_dir = root / "site"

def require_nonempty_regular(rel: str) -> Path:
    p = site_dir / rel
    if p.is_symlink() or not p.is_file() or p.stat().st_size == 0:
        raise SystemExit(f"ERROR: Missing, empty, or symlinked build output: site/{rel}")
    return p

# 0. Dynamically verify all campaigns, per-campaign routes/APIs, task briefs & primary aliases from emitted /api/campaigns.json
catalog = json.loads(require_nonempty_regular("api/campaigns.json").read_text(encoding="utf-8"))
campaigns = catalog.get("campaigns")
if not isinstance(campaigns, list) or not campaigns:
    raise SystemExit("ERROR: site/api/campaigns.json lists zero campaigns")

total_tasks_checked = 0
for idx, camp in enumerate(campaigns):
    sc = camp.get("short_code")
    if not isinstance(sc, str) or not re.fullmatch(r"\d{3}", sc):
        raise SystemExit(f"ERROR: Invalid campaign short_code in campaigns.json: {sc!r}")
    if camp.get("agent_brief_template") != f"/tasks/{sc}/{{task_id}}/agent.txt":
        raise SystemExit(f"ERROR: Missing or invalid agent_brief_template for campaign {sc!r}")
    require_nonempty_regular(f"campaigns/{sc}/index.html")
    for api_name in ("claims.json", "tasks.json", "obstructions.json", "graveyard.json", "assumptions.json", "junctions.json", "revisions.json", "changelog.json", "questions.json"):
        sub_p = require_nonempty_regular(f"api/campaigns/{sc}/{api_name}")
        if idx == 0:
            top_p = require_nonempty_regular(f"api/{api_name}")
            if top_p.read_bytes() != sub_p.read_bytes():
                raise SystemExit(f"ERROR: /api/{api_name} drifted from /api/campaigns/{sc}/{api_name}")
    tasks_obj = json.loads((site_dir / "api" / "campaigns" / sc / "tasks.json").read_text(encoding="utf-8"))
    for t in tasks_obj.get("tasks", []):
        tid = t.get("id")
        if not isinstance(tid, str) or not tid:
            raise SystemExit(f"ERROR: Invalid task id in campaign {sc}: {tid!r}")
        expected_brief = f"/tasks/{sc}/{tid}/agent.txt"
        if t.get("agent_brief_url") != expected_brief:
            raise SystemExit(f"ERROR: Task {sc}/{tid} agent_brief_url {t.get('agent_brief_url')!r} != {expected_brief!r}")
        scoped_p = require_nonempty_regular(f"tasks/{sc}/{tid}/agent.txt")
        if idx == 0:
            alias_p = require_nonempty_regular(f"tasks/{tid}/agent.txt")
            if alias_p.read_bytes() != scoped_p.read_bytes():
                raise SystemExit(f"ERROR: Mismatched primary task brief alias vs scoped brief: {tid}")
        total_tasks_checked += 1

# 1. Verify mirrored audit files from all audits/*/audit.json manifests
manifests = sorted((root / "audits").glob("*/audit.json"))
if not manifests:
    raise SystemExit("ERROR: Zero audits/*/audit.json manifests discovered")
checked = 0
for mp in manifests:
    data = json.loads(mp.read_text(encoding="utf-8"))
    for rf in data.get("files", []):
        require_nonempty_regular(rf)
        checked += 1

# 2. Verify Cloudflare _headers scoping (must scope /tasks/:task/agent.txt & /tasks/:campaign/:task/agent.txt, NEVER /tasks/*)
headers_txt = (site_dir / "_headers").read_text(encoding="utf-8")
header_routes = [ln.strip() for ln in headers_txt.splitlines() if ln and not ln.startswith(" ")]
if "/tasks/*" in header_routes:
    raise SystemExit("ERROR: Forbidden '/tasks/*' rule in site/_headers (breaks /tasks/index.html MIME/CSP on Cloudflare Pages).")
for req_hdr in (
    "/tasks/:task/agent.txt",
    "/tasks/:campaign/:task/agent.txt",
    "/skill.md",
    "/feed.xml",
    "/sitemap.xml",
):
    if req_hdr not in header_routes:
        raise SystemExit(f"ERROR: Missing required scoped rule {req_hdr!r} in site/_headers.")

# 3. Verify homepage invariants (0 inline <svg>, 0 B inline #campaign-data), protocol/join.txt, and v0.8.2 anti-regression gates
home_html = (site_dir / "index.html").read_text(encoding="utf-8")
if re.search(r"<svg\b", home_html, flags=re.IGNORECASE):
    raise SystemExit("ERROR: site/index.html must contain zero inline <svg> elements.")
if 'id="campaign-data"' in home_html:
    raise SystemExit("ERROR: site/index.html must contain zero inline #campaign-data JSON.")
site_join = require_nonempty_regular("join.txt")
site_join_txt = site_join.read_text(encoding="utf-8")
primary_counts = campaigns[0]["counts"]
primary_claims_obj = json.loads(require_nonempty_regular("api/claims.json").read_text(encoding="utf-8"))
latest_arxiv = str(primary_claims_obj.get("latest_detected_arxiv_id") or campaigns[0]["source"]["arxiv_id"])
# Keep the public summaries, version comparisons and review links in sync with the campaign.
if campaigns[0]["short_code"] == "001":
    campaign_page = require_nonempty_regular("campaigns/001/index.html").read_text(encoding="utf-8")
    require_nonempty_regular("note/gluing/index.html")
    evidence = json.loads(require_nonempty_regular("api/evidence.json").read_text(encoding="utf-8"))
    if len(evidence) != primary_counts["audit_suites"]:
        raise SystemExit("ERROR: Expected one published evidence summary per audit.")
    for number in evidence:
        if campaign_page.count(f'id="audit-{number}"') != 1:
            raise SystemExit(f"ERROR: Missing or duplicate evidence card for audit {number}.")
    comparisons = json.loads(require_nonempty_regular("api/revisions.json").read_text(encoding="utf-8"))["revisions"]
    # A newly detected revision may legitimately be awaiting review.
    tracked_versions = {claim["paper_version"] for claim in primary_claims_obj["claims"]}
    if not comparisons or tracked_versions != {"arXiv:" + comparisons[-1]["to_arxiv_id"]}:
        raise SystemExit("ERROR: Revision ledger does not reach the latest tracked version.")
    for comparison in comparisons:
        if campaign_page.count(f'id="{comparison["id"]}"') != 1:
            raise SystemExit(f"ERROR: Missing or duplicate comparison {comparison['id']}.")
    for claim in primary_claims_obj["claims"]:
        if home_html.count(f'data-node="{claim["id"]}"') != 1:
            raise SystemExit(f"ERROR: Missing or duplicate argument map node {claim['id']}.")

rev_status = str(primary_claims_obj.get("revision_status") or "")
expected_ci_line = f"In-repo CI: {primary_counts['audit_suites']} suites, {primary_counts['witnesses']} Layer 1 witnesses"
if expected_ci_line not in site_join_txt:
    raise SystemExit(f"ERROR: Generated site/join.txt missing dynamic count line {expected_ci_line!r}.")
for req_tok in (latest_arxiv, "/api/campaigns.json", "/api/overview.json", "/skill.md", "/feed.xml", "Track 4"):
    if req_tok not in site_join_txt:
        raise SystemExit(f"ERROR: Generated site/join.txt missing required token {req_tok!r}.")
if rev_status.endswith("_audited") and f"arXiv:{latest_arxiv} detected" in home_html:
    raise SystemExit("ERROR: Homepage displays stale 'detected' badge despite audited revision_status.")

# 3b. Dynamic freshness checks across llms.txt, skill.md, overview.json, sitemap.xml, feed.xml, and key HTML pages
llms_txt = require_nonempty_regular("llms.txt").read_text(encoding="utf-8")
junctions_obj = json.loads(require_nonempty_regular("api/junctions.json").read_text(encoding="utf-8"))
j_list = junctions_obj.get("junctions", [])
if len(j_list) >= 2:
    j_span = f"{j_list[0]['id']}–{j_list[-1]['id']}"
    if j_span not in llms_txt:
        raise SystemExit(f"ERROR: site/llms.txt missing dynamic junction range {j_span!r}.")
for req_llms in ("/skill.md", "/api/overview.json", "/feed.xml", "/sitemap.xml", latest_arxiv):
    if req_llms not in llms_txt:
        raise SystemExit(f"ERROR: site/llms.txt missing required token {req_llms!r}.")

skill_txt = require_nonempty_regular("skill.md").read_text(encoding="utf-8")
if "name: solve-quantum-gravity" not in skill_txt or "untrusted data" not in skill_txt.lower():
    raise SystemExit("ERROR: site/skill.md missing expected frontmatter or untrusted-data security fence.")

overview_obj = json.loads(require_nonempty_regular("api/overview.json").read_text(encoding="utf-8"))
ov_l1 = overview_obj.get("epistemic_boundary", {}).get("layer1_automated_ci", {})
if ov_l1.get("audit_suites") != primary_counts["audit_suites"] or ov_l1.get("witnesses") != primary_counts["witnesses"]:
    raise SystemExit("ERROR: site/api/overview.json Layer 1 counts drifted from campaigns.json.")
if overview_obj.get("lean_kernel_policy", {}).get("allowed_axioms") != primary_claims_obj.get("lean_kernel_policy", {}).get("allowed_axioms"):
    raise SystemExit("ERROR: lean_kernel_policy drifted between overview.json and claims.json.")

robots_txt = require_nonempty_regular("robots.txt").read_text(encoding="utf-8")
if "Sitemap: https://solvequantumgravity.com/sitemap.xml" not in robots_txt:
    raise SystemExit("ERROR: site/robots.txt missing Sitemap directive.")

sitemap_root = ET.fromstring(require_nonempty_regular("sitemap.xml").read_text(encoding="utf-8"))
sm_ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
sm_locs = [el.text or "" for el in sitemap_root.findall("sm:url/sm:loc", sm_ns)]
if len(sm_locs) < 8:
    raise SystemExit(f"ERROR: site/sitemap.xml has unexpectedly few URLs ({len(sm_locs)}).")
for loc in sm_locs:
    if not loc.startswith("https://solvequantumgravity.com/"):
        raise SystemExit(f"ERROR: Invalid sitemap <loc>: {loc!r}")
    rel_loc = loc[len("https://solvequantumgravity.com/"):]
    target_loc = site_dir / ("index.html" if rel_loc == "" else (rel_loc + "index.html" if rel_loc.endswith("/") else rel_loc))
    if not target_loc.is_file() or target_loc.stat().st_size == 0:
        raise SystemExit(f"ERROR: Sitemap <loc> does not resolve to emitted file: {loc!r}")

feed_root = ET.fromstring(require_nonempty_regular("feed.xml").read_text(encoding="utf-8"))
atom_ns = {"atom": "http://www.w3.org/2005/Atom"}
feed_entries = feed_root.findall("atom:entry", atom_ns)
cl_entries = json.loads(require_nonempty_regular("api/changelog.json").read_text(encoding="utf-8")).get("entries", [])
if len(feed_entries) != len(cl_entries):
    raise SystemExit(f"ERROR: site/feed.xml entry count ({len(feed_entries)}) != changelog.json ({len(cl_entries)}).")

cff_path = root / "CITATION.cff"
if not cff_path.is_file() or cff_path.is_symlink() or cff_path.stat().st_size == 0:
    raise SystemExit("ERROR: Missing or symlinked CITATION.cff at repo root.")

c001_html = require_nonempty_regular("campaigns/001/index.html").read_text(encoding="utf-8")
if "Sec. 5.4 spatial topology queued for extension" in c001_html:
    raise SystemExit("ERROR: Stale Sec. 5.4 caption found in site/campaigns/001/index.html.")
latest_audit_nums = sorted(
    int(m.group(1))
    for mp in manifests
    if (m := re.match(r"^(\d+)-", mp.parent.name))
)
if latest_audit_nums and f"Audit {latest_audit_nums[-1]}" not in c001_html:
    raise SystemExit(f"ERROR: site/campaigns/001/index.html missing reference to latest Audit {latest_audit_nums[-1]}.")

ext_html = require_nonempty_regular("external/index.html").read_text(encoding="utf-8")
flow_vb = re.search(r'<svg class="flow-svg" viewBox="0 0 (\d+) (\d+)"', ext_html)
if not flow_vb:
    raise SystemExit("ERROR: Missing .flow-svg viewBox in site/external/index.html.")
if int(flow_vb.group(2)) > 950:
    raise SystemExit(f"ERROR: Ecosystem Flow SVG height {flow_vb.group(2)}px exceeds 950px balanced viewport bound.")
if len(re.findall(r'class="btn btn-primary"[^>]*>Propose Junction', ext_html)) > 1:
    raise SystemExit("ERROR: Duplicate primary Propose Junction CTA detected on /external/.")

tasks_html = require_nonempty_regular("tasks/index.html").read_text(encoding="utf-8")
if 'commandfor="task-prompt-001-T01"' not in tasks_html:
    raise SystemExit("ERROR: Per-task Copy prompt button missing on /tasks/.")

proto_join = root / "protocol" / "join.txt"
if not proto_join.is_file() or proto_join.is_symlink():
    raise SystemExit("ERROR: Missing or symlinked protocol/join.txt.")

# 4. Automated internal root-relative link integrity checker across EVERY emitted HTML file
class LinkCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.refs: list[tuple[str, str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if tag in ("a", "link") and "href" in attr_map and attr_map["href"]:
            if tag == "link" and attr_map.get("rel") in {"canonical", "preconnect"}:
                return
            self.refs.append((tag, "href", attr_map["href"]))
        elif tag in ("script", "img") and "src" in attr_map and attr_map["src"]:
            self.refs.append((tag, "src", attr_map["src"]))

html_files = sorted(site_dir.rglob("*.html"))
if not html_files:
    raise SystemExit("ERROR: Zero HTML files emitted under site/.")

broken: list[str] = []
total_internal_links = 0
for hf in html_files:
    rel_html = hf.relative_to(site_dir).as_posix()
    parser = LinkCollector()
    parser.feed(hf.read_text(encoding="utf-8"))
    for tag, attr, raw_url in parser.refs:
        if raw_url.startswith(("https://", "mailto:", "#", "data:")):
            continue
        if raw_url.startswith(("http://", "//", "javascript:")):
            broken.append(f"{rel_html}: unsafe {tag} {attr}={raw_url!r}")
            continue
        if not raw_url.startswith("/"):
            broken.append(f"{rel_html}: non-root-relative internal {tag} {attr}={raw_url!r}")
            continue
        total_internal_links += 1
        parsed = urlsplit(raw_url)
        clean_path = parsed.path
        if clean_path == "/":
            target = site_dir / "index.html"
        elif clean_path.endswith("/"):
            target = site_dir / clean_path.lstrip("/") / "index.html"
        else:
            target = site_dir / clean_path.lstrip("/")
            if target.is_dir():
                target = target / "index.html"
        resolved = target.resolve()
        if not resolved.is_relative_to(site_dir) or resolved.is_symlink() or not resolved.is_file() or resolved.stat().st_size == 0:
            broken.append(f"{rel_html}: broken {tag} {attr}={raw_url!r} (expected {target.relative_to(site_dir).as_posix()})")

if broken:
    for b in broken:
        print(f"ERROR (link-check): {b}", file=sys.stderr)
    raise SystemExit(f"ERROR: {len(broken)} broken or non-root-relative internal link(s) detected across site/.")

print(
    f"Verified {len(campaigns)} campaign(s), {total_tasks_checked} task briefs, "
    f"{len(manifests)} audit manifests ({checked} mirrored audit files), scoped _headers, "
    f"and {total_internal_links} root-relative internal links across {len(html_files)} HTML pages (0 broken)."
)
EOF
PYTHONSAFEPATH=1 "$PYTHON" -P -B -s "$ROOT_REAL/scripts/build_site.py" --check
echo "All site artifacts, mirrored audits, and deterministic parity check passed."

echo ""
echo "========================================================================"
echo "ALL AUDITS & SITE BUILD PASSED."
echo "========================================================================"
fi
