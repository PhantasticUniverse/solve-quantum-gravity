#!/usr/bin/env python3
"""
Deterministic Lean 4 policy checker for solvequantumgravity.com (Layer 1 CI Gate).

Enforces across EVERY Lean package under `audits/*/`:
  1. Zero symlinks anywhere under `audits/`, zero stray top-level `audits/*.lean`, zero `.lean`
     files hidden inside dot-directories (e.g., `.lake/`), and zero git-tracked build caches
     (`.lake/`, `.olean`, `.ilean`, `.trace`).
  2. Exact pinned `lean-toolchain` (`leanprover/lean4:v4.36.0`).
  3. No `lakefile.lean`; strict `tomllib`-validated `lakefile.toml` schema allowlist
     (forbids remote `[[require]]`, `lean_exe`, `extern_lib`, `precompileModules`, `srcDir`,
     hooks; requires validated `name`/`version`, `defaultTargets` matching declared `lean_lib`s,
     and exact `moreLeanArgs = ["-DwarningAsError=true"]`); validates `lake-manifest.json` if
     present (`packages == []`, `lakeDir == ".lake"`).
  4. Defense-in-depth lexer-aware static scan banning cheats, raw/interpolated string desync
     tricks, compiler/option overrides, custom notations/syntax, and metaprogramming constructs.
  5. Clean rebuild from scratch (wipes `.lake/` before `lake build` so forged `.olean` caches
     can never bypass typechecking).
  6. **Isolated kernel/environment audit:** Loads compiled `.olean`s strictly as inert data via
     `Lean.importModules #[...] {} (loadExts := false)` — NEVER `import`ing untrusted user modules
     into the auditor's elaboration environment — verifies `env.header.isModule == false`, enforces
     strict import allowlist (`Init`, `Init.*`, and package modules ONLY — NEVER `Lean` or `Lake`),
     rejects `.axiomInfo` / `.opaqueInfo` / `ci.isUnsafe`, and checks `Lean.collectAxioms` on
     EVERY constant in EVERY module against `{propext, Classical.choice, Quot.sound}` ONLY.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

PINNED_TOOLCHAIN = "leanprover/lean4:v4.36.0"
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
ALLOWED_LAKE_TOP_KEYS = {"name", "version", "defaultTargets", "lean_lib"}
ALLOWED_LIB_KEYS = {"name", "moreLeanArgs"}

BANNED_PATTERNS = [
    (r"\bsorry\b", "sorry"),
    (r"\bsorryAx\b", "sorryAx"),
    (r"\badmit\b", "admit"),
    (r"\baxiom\b", "custom axiom declaration"),
    (r"\bnative_decide\b", "native_decide"),
    (r"\binitialize\b", "initialize"),
    (r"\bbuiltin_initialize\b", "builtin_initialize"),
    (r"#eval\b", "#eval"),
    (r"\bmacro\b", "macro"),
    (r"\bmacro_rules\b", "macro_rules"),
    (r"\bbuiltin_macro\b", "builtin_macro"),
    (r"\bsyntax\b", "syntax"),
    (r"\bbuiltin_syntax\b", "builtin_syntax"),
    (r"\bdeclare_syntax_cat\b", "declare_syntax_cat"),
    (r"\belab\b", "elab"),
    (r"\belab_rules\b", "elab_rules"),
    (r"\bbuiltin_elab\b", "builtin_elab"),
    (r"\bcommand_elab\b", "command_elab"),
    (r"\bterm_elab\b", "term_elab"),
    (r"\btactic_elab\b", "tactic_elab"),
    (r"\bsimproc\b", "simproc"),
    (r"\bdsimproc\b", "dsimproc"),
    (r"\bnotation\b", "notation"),
    (r"\binfix[lr]?\b", "infix"),
    (r"\bprefix\b", "prefix"),
    (r"\bpostfix\b", "postfix"),
    (r"\brun_cmd\b", "run_cmd"),
    (r"\bunsafe\b", "unsafe"),
    (r"\bpartial\b", "partial"),
    (r"\bimplemented_by\b", "implemented_by"),
    (r"\bextern\b", "extern"),
    (r"\bopaque\b", "opaque"),
    (r"\bcsimp\b", "csimp"),
    (r"\bset_option\b", "set_option"),
    (r"\bmodule\b", "module system header"),
    (r"\bimport\s+(?:Lean|Lake)\b", "import Lean/Lake"),
    (r"@\[[^\]]*\binit\b", "@[init] attribute"),
    (r"\battribute\s+\[[^\]]*\binit\b", "attribute [init]"),
]


def _is_ident_char(ch: str) -> bool:
    return ch.isalnum() or ch in {"_", "'", "?"}


def strip_lean_comments(src: str) -> str:
    """
    Fail-closed lexer-aware Lean comment stripper preserving exact line numbers.

    - Handles `--` line comments and nested `/- ... -/` block comments.
    - Tracks `"..."` string literals (with escapes, preserving `\\n` line counts), `'...'` char
      literals (distinguished from primed identifiers like `k'`), and `«...»` guillemet names.
    - Explicitly rejects raw strings (`r#*"`) and interpolated strings (`s!"`, `f!"`, `m!"`, `c!"`)
      at depth 0 to prevent any lexer desynchronization tricks.
    """
    out: list[str] = []
    i = 0
    n = len(src)
    depth = 0
    while i < n:
        ch = src[i]
        if depth == 0:
            # Fail-closed on Lean 4 raw strings r#"..."# (and r##"..."##, etc.)
            if ch == "r" and (i == 0 or not _is_ident_char(src[i - 1])):
                j = i + 1
                while j < n and src[j] == "#":
                    j += 1
                if j > i + 1 and j < n and src[j] == '"':
                    line_no = src[:i].count("\n") + 1
                    raise ValueError(f"Raw string literal `r#\"...\"#` forbidden in audit Lean files (line {line_no})")

            # Fail-closed on interpolated strings s!"...", f!"...", m!"...", c!"..."
            if ch in {"s", "f", "m", "c"} and (i == 0 or not _is_ident_char(src[i - 1])):
                if i + 2 < n and src[i + 1] == "!" and src[i + 2] == '"':
                    line_no = src[:i].count("\n") + 1
                    raise ValueError(f"Interpolated string literal `{ch}!\"...\"` forbidden in audit Lean files (line {line_no})")

            # Double-quoted string literal
            if ch == '"':
                out.append('"')
                i += 1
                closed = False
                while i < n:
                    c = src[i]
                    if c == "\\" and i + 1 < n:
                        nxt = src[i + 1]
                        out.append(" \n" if nxt == "\n" else "  ")
                        i += 2
                    elif c == '"':
                        out.append('"')
                        i += 1
                        closed = True
                        break
                    else:
                        out.append("\n" if c == "\n" else " ")
                        i += 1
                if not closed:
                    raise ValueError("Unterminated string literal in Lean source")
                continue

            # Guillemet-escaped identifier «...»
            if ch == "«":
                out.append("«")
                i += 1
                closed = False
                while i < n:
                    c = src[i]
                    out.append(c)
                    i += 1
                    if c == "»":
                        closed = True
                        break
                if not closed:
                    raise ValueError("Unterminated guillemet identifier in Lean source")
                continue

            # Character literal (only when NOT immediately preceded by an identifier character)
            if ch == "'" and (i == 0 or not _is_ident_char(src[i - 1])):
                if i + 3 < n and src[i + 1] == "\\" and src[i + 3] == "'":
                    out.append("'  '")
                    i += 4
                    continue
                if i + 2 < n and src[i + 1] not in {"'", "\\", "\n"} and src[i + 2] == "'":
                    out.append("' '")
                    i += 3
                    continue

            # Line comment
            if src[i : i + 2] == "--":
                while i < n and src[i] != "\n":
                    i += 1
                continue

            # Block comment start
            if src[i : i + 2] == "/-":
                depth = 1
                i += 2
                continue

            out.append(ch)
            i += 1
        else:
            if src[i : i + 2] == "/-":
                depth += 1
                i += 2
            elif src[i : i + 2] == "-/":
                depth -= 1
                i += 2
            else:
                if ch == "\n":
                    out.append("\n")
                i += 1

    if depth != 0:
        raise ValueError("Unterminated block comment in Lean source")
    return "".join(out)


def check_audits_tree_hygiene(repo_root: Path, audits_dir: Path) -> str | None:
    """Reject symlinks, stray top-level audits/*.lean, hidden dot-dir .lean files, and tracked .lake/."""
    for dirpath, dirnames, filenames in os.walk(audits_dir, followlinks=False):
        dp = Path(dirpath)
        for dname in list(dirnames):
            full_d = dp / dname
            if full_d.is_symlink():
                return f"Forbidden symlink directory under audits/: {full_d.relative_to(repo_root)}"
            if dname == ".lake":
                # Do not traverse .lake for normal source discovery, but reject any .lean placed inside it!
                for sub_root, sub_dirs, sub_files in os.walk(full_d, followlinks=False):
                    sr = Path(sub_root)
                    for sd in sub_dirs:
                        if (sr / sd).is_symlink():
                            return f"Forbidden symlink inside .lake: {(sr / sd).relative_to(repo_root)}"
                    for sf in sub_files:
                        p = sr / sf
                        if p.is_symlink():
                            return f"Forbidden symlink inside .lake: {p.relative_to(repo_root)}"
                        if sf.endswith(".lean"):
                            return f"Forbidden .lean source hidden inside .lake/: {p.relative_to(repo_root)}"
                dirnames.remove(dname)
            elif dname.startswith("."):
                return f"Forbidden dot-directory under audits/: {full_d.relative_to(repo_root)}"
        for fname in filenames:
            full_f = dp / fname
            if full_f.is_symlink():
                return f"Forbidden symlink file under audits/: {full_f.relative_to(repo_root)}"
            if dp == audits_dir and fname.endswith(".lean"):
                return f"Stray top-level Lean file forbidden (must live inside a package dir): {full_f.relative_to(repo_root)}"

    # Reject any git-tracked .lake/ or compiled Lean artifacts (.olean/.ilean/.trace)
    if (repo_root / ".git").exists():
        tracked = subprocess.run(
            ["git", "ls-files", "audits/"],
            cwd=repo_root,
            capture_output=True,
            text=True,
        )
        if tracked.returncode == 0:
            for rel in tracked.stdout.splitlines():
                parts = Path(rel).parts
                if ".lake" in parts or rel.endswith((".olean", ".ilean", ".trace", ".hash")):
                    return f"Forbidden tracked Lean build artifact in git: {rel}"
    return None


def validate_lakefile_and_toolchain(pkg_dir: Path) -> tuple[list[str], str | None]:
    """Validate pinned lean-toolchain, lake-manifest.json (if present), and strict lakefile.toml allowlist."""
    if (pkg_dir / "lakefile.lean").exists():
        return [], f"{pkg_dir.name}/lakefile.lean is forbidden; use declarative lakefile.toml."

    tc_path = pkg_dir / "lean-toolchain"
    if not tc_path.is_file():
        return [], f"{pkg_dir.name} missing lean-toolchain (required: {PINNED_TOOLCHAIN})."
    tc_val = tc_path.read_text(encoding="utf-8").strip()
    if tc_val != PINNED_TOOLCHAIN:
        return [], f"{pkg_dir.name}/lean-toolchain must equal {PINNED_TOOLCHAIN!r}, got {tc_val!r}."

    manifest_path = pkg_dir / "lake-manifest.json"
    if manifest_path.exists():
        try:
            mf = json.loads(manifest_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            return [], f"{pkg_dir.name}/lake-manifest.json invalid JSON: {exc}"
        if mf.get("packages") != [] or mf.get("lakeDir") != ".lake":
            return [], (
                f"{pkg_dir.name}/lake-manifest.json must have packages=[] and lakeDir='.lake', "
                f"got packages={mf.get('packages')!r}, lakeDir={mf.get('lakeDir')!r}."
            )

    toml_path = pkg_dir / "lakefile.toml"
    if not toml_path.is_file():
        return [], f"{pkg_dir.name} contains .lean files without lakefile.toml."

    try:
        cfg = tomllib.loads(toml_path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        return [], f"{pkg_dir.name}/lakefile.toml invalid TOML: {exc}"

    extra_top = set(cfg.keys()) - ALLOWED_LAKE_TOP_KEYS
    if extra_top:
        return [], f"{pkg_dir.name}/lakefile.toml contains disallowed top-level key(s): {sorted(extra_top)}"

    pkg_name = cfg.get("name")
    if not isinstance(pkg_name, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+", pkg_name):
        return [], f"{pkg_dir.name}/lakefile.toml invalid package name: {pkg_name!r}"
    if "version" in cfg:
        pkg_ver = cfg["version"]
        if not isinstance(pkg_ver, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+", pkg_ver):
            return [], f"{pkg_dir.name}/lakefile.toml invalid version string: {pkg_ver!r}"

    libs = cfg.get("lean_lib")
    if not isinstance(libs, list) or not libs:
        return [], f"{pkg_dir.name}/lakefile.toml must declare at least one [[lean_lib]] table."

    lib_names: list[str] = []
    for lib in libs:
        if not isinstance(lib, dict):
            return [], f"{pkg_dir.name}/lakefile.toml has malformed [[lean_lib]] entry."
        extra_lib = set(lib.keys()) - ALLOWED_LIB_KEYS
        if extra_lib:
            return [], f"{pkg_dir.name}/lakefile.toml [[lean_lib]] has disallowed key(s): {sorted(extra_lib)}"
        name = lib.get("name")
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", name):
            return [], f"{pkg_dir.name}/lakefile.toml invalid lean_lib name: {name!r}"
        if lib.get("moreLeanArgs") != ["-DwarningAsError=true"]:
            return [], (
                f"{pkg_dir.name}/lakefile.toml [[lean_lib]] {name!r} must set exact "
                'moreLeanArgs = ["-DwarningAsError=true"].'
            )
        lib_names.append(name)

    default_targets = cfg.get("defaultTargets")
    if not isinstance(default_targets, list) or set(default_targets) != set(lib_names):
        return [], (
            f"{pkg_dir.name}/lakefile.toml defaultTargets must match declared lean_lib names {lib_names}, "
            f"got {default_targets!r}."
        )

    return lib_names, None


def build_isolated_kernel_audit_script(mod_names: list[str]) -> str:
    """
    Generate an ISOLATED Lean 4 kernel/environment inspector.

    CRITICAL SECURITY INVARIANT: This script imports `Lean` ONLY and NEVER imports untrusted user
    modules into its elaboration environment (so user notations, macros, or `@[command_elab]`
    declarations can NEVER hijack `#eval` or `Lean.collectAxioms`). Compiled `.olean`s are loaded
    strictly as inert data with `loadExts := false`.
    """
    import_entries = ", ".join(f"{{ module := `{m} }}" for m in mod_names)
    mod_list = ", ".join(f"`{m}" for m in mod_names)
    return f"""import Lean

open Lean in
#eval show IO Unit from do
  initSearchPath (← findSysroot)
  let mods : List Name := [{mod_list}]
  let env ← importModules #[{import_entries}] {{}} (loadExts := false)
  if env.header.isModule then
    throw <| IO.userError "DISALLOWED_MODULE_SYSTEM"

  -- 1. Enforce strict import allowlist across the entire transitive module graph
  --    (ONLY `Init`, `Init.*`, and this package's own validated modules; NEVER `Lean` or `Lake`!)
  for mName in env.header.moduleNames do
    let isInit := mName == `Init || mName.getRoot == `Init
    let isPkg := mods.contains mName
    if !isInit && !isPkg then
      throw <| IO.userError s!"DISALLOWED_IMPORT {{mName}}"

  -- 2. Inspect EVERY constant declared in EVERY package module
  let allowed : List Name := [`propext, `Classical.choice, `Quot.sound]
  let mut totalConsts : Nat := 0
  let mut totalThms : Nat := 0
  for modName in mods do
    let some idx := env.getModuleIdx? modName
      | throw <| IO.userError s!"MODULE_NOT_FOUND {{modName}}"
    let modData := env.header.moduleData[idx.toNat]!
    for c in modData.constNames do
      match env.find? c with
      | none => throw <| IO.userError s!"MISSING_CONSTANT {{c}}"
      | some ci =>
        if ci.isUnsafe then
          throw <| IO.userError s!"DISALLOWED_UNSAFE {{c}}"
        match ci with
        | .axiomInfo _ => throw <| IO.userError s!"DISALLOWED_AXIOM_DECL {{c}}"
        | .opaqueInfo _ => throw <| IO.userError s!"DISALLOWED_OPAQUE_DECL {{c}}"
        | .thmInfo _ => totalThms := totalThms + 1
        | _ => pure ()
      let (axs, _) ← Core.CoreM.toIO (Lean.collectAxioms c)
        {{ fileName := "<audit>", fileMap := default }}
        {{ env := env }}
      for ax in axs do
        if !allowed.contains ax then
          throw <| IO.userError s!"DISALLOWED_AXIOM {{c}} uses {{ax}}"
      totalConsts := totalConsts + 1
  if totalThms == 0 then
    throw <| IO.userError "NO_THEOREMS_DECLARED"
  IO.println s!"ISOLATED_AXIOM_AUDIT_OK consts={{totalConsts}} thms={{totalThms}}"
"""


def check_package(pkg_dir: Path) -> int:
    print(f"Checking Lean package: {pkg_dir.name}")

    lib_names, err = validate_lakefile_and_toolchain(pkg_dir)
    if err:
        print(f"  ERROR: {err}", file=sys.stderr)
        return 1

    lean_files = sorted(p for p in pkg_dir.rglob("*.lean") if ".lake" not in p.parts)
    if not lean_files:
        print(f"  ERROR: No .lean files found in {pkg_dir.name}", file=sys.stderr)
        return 1

    all_imports: list[str] = []
    for lf in lean_files:
        rel = lf.relative_to(pkg_dir).with_suffix("")
        if not rel.parts or rel.parts[0] not in lib_names:
            print(
                f"  ERROR: Lean source {lf.relative_to(pkg_dir)} is outside declared lean_lib roots {lib_names}.",
                file=sys.stderr,
            )
            return 1
        mod_name = ".".join(rel.parts)
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z][A-Za-z0-9_]*)*", mod_name):
            print(f"  ERROR: Invalid Lean module name: {mod_name!r}", file=sys.stderr)
            return 1

        raw = lf.read_text(encoding="utf-8")
        try:
            stripped = strip_lean_comments(raw)
        except ValueError as exc:
            print(f"  ERROR: {lf.name}: {exc}", file=sys.stderr)
            return 1

        for pattern, label in BANNED_PATTERNS:
            for m in re.finditer(pattern, stripped, flags=re.MULTILINE):
                line_no = stripped[: m.start()].count("\n") + 1
                print(f"  ERROR: Banned construct `{label}` in {lf.name}:{line_no}", file=sys.stderr)
                return 1
        all_imports.append(mod_name)

    # 1. Clean .lake/ before building so forged/stale .olean caches can NEVER bypass typechecking
    lake_dir = pkg_dir / ".lake"
    if lake_dir.exists():
        shutil.rmtree(lake_dir)

    build = subprocess.run(["lake", "build"], cwd=pkg_dir, capture_output=True, text=True)
    if build.returncode != 0:
        print(build.stdout)
        print(build.stderr, file=sys.stderr)
        return build.returncode

    # 2. Isolated kernel/environment inspection (`importModules (loadExts := false)`)
    audit_script = build_isolated_kernel_audit_script(all_imports)
    ax_proc = subprocess.run(
        ["lake", "env", "lean", "--stdin"],
        cwd=pkg_dir,
        input=audit_script,
        capture_output=True,
        text=True,
    )
    if ax_proc.returncode != 0:
        print(ax_proc.stdout)
        print(ax_proc.stderr, file=sys.stderr)
        return ax_proc.returncode

    m = re.search(r"ISOLATED_AXIOM_AUDIT_OK consts=(\d+) thms=(\d+)", ax_proc.stdout)
    if not m:
        print(f"  ERROR: Unexpected kernel axiom audit output:\n{ax_proc.stdout}", file=sys.stderr)
        return 1

    total_consts, total_thms = int(m.group(1)), int(m.group(2))
    print(
        f"  [PASS] {pkg_dir.name}: {total_thms} theorems ({total_consts} total constants) "
        f"isolated-kernel-checked (loadExts=false, Init-only imports), 0 warnings, "
        f"standard axioms only {sorted(ALLOWED_AXIOMS)}."
    )
    return 0


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    audits_dir = repo_root / "audits"

    hygiene_err = check_audits_tree_hygiene(repo_root, audits_dir)
    if hygiene_err:
        print(f"ERROR: {hygiene_err}", file=sys.stderr)
        return 1

    pkg_dirs = sorted(
        d
        for d in audits_dir.iterdir()
        if d.is_dir()
        and (
            (d / "lakefile.toml").exists()
            or (d / "lakefile.lean").exists()
            or any(p for p in d.rglob("*.lean") if ".lake" not in p.parts)
        )
    )
    if not pkg_dirs:
        print("No Lean packages found under audits/.", file=sys.stderr)
        return 1
    for pkg in pkg_dirs:
        rc = check_package(pkg)
        if rc != 0:
            return rc
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
