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
     hooks, reserved stdlib roots `{Init, Lean, Std, Lake, Leanpkg}`, leading dots or `..`;
     requires `defaultTargets` matching declared `lean_lib`s and exact
     `moreLeanArgs = ["-DwarningAsError=true"]`); validates `lake-manifest.json` as a JSON object
     with `packages == []` and `lakeDir == ".lake"` if present.
  4. Fail-closed lexer-aware static scan rejecting comments-masked cheats, guillemet identifiers
     `«...»`, raw strings (`r#*"`), interpolated/macro strings (`... ! "..."`), `{`/`}` inside
     strings, non-allowlisted `import` targets, balanced-bracket banned attributes (`@[...]` /
     `attribute [...]`), compiler/option overrides, notations/syntax, and metaprogramming.
  5. Clean rebuild from scratch (wipes `.lake/` before `lake build` so forged `.olean` caches
     can never bypass typechecking), followed by a strict post-build `.olean*` filesystem
     whitelist verifying zero unexpected or shadowing `.olean*` artifacts exist.
  6. **Isolated kernel/environment audit (NEVER run under `lake env`):** Runs `lean --stdin`
     directly with `LEAN_PATH` cleared so `import Lean` loads strictly from the trusted sysroot,
     appends the package `.lake/build/lib/lean` directory AFTER `getBuiltinSearchPath` (sysroot
     first), loads compiled `.olean`s strictly as inert data with `loadExts := false`, checks
     `modData.isModule == false` on EVERY package module, enforces `Init`/`Init.*`/package-only
     transitive imports, rejects `.axiomInfo`/`.opaqueInfo`/`isUnsafe`, checks `Lean.collectAxioms`
     on EVERY constant against `{propext, Classical.choice, Quot.sound}`, and verifies exact
     stdout + empty stderr.
  7. **Independent kernel proof-term replay:** Runs the official bundled Lean 4.36.0 `leanchecker`
     binary (`<sysroot>/bin/leanchecker`) on every declared module with sysroot FIRST in
     `LEAN_PATH`.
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
RESERVED_STDLIB_ROOTS = {"init", "lean", "std", "lake", "leanpkg"}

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
    (r"\bdbg_trace\b", "dbg_trace"),
    (r"\bprintln!", "println!"),
    (r"\bthrowNamedError\b", "throwNamedError"),
    (r"\blogNamedError\b", "logNamedError"),
    (r"\blogNamedWarning\b", "logNamedWarning"),
]

BANNED_ATTR_TOKENS = {
    "init",
    "tactic",
    "delab",
    "app_unexpander",
    "export",
    "extern",
    "implemented_by",
    "csimp",
    "macro",
    "macro_expander",
    "command_elab",
    "term_elab",
    "tactic_elab",
    "simproc",
    "dsimproc",
    "unsafe",
}


def _is_ident_char(ch: str) -> bool:
    return ch.isalnum() or ch in {"_", "'", "?"}


def strip_lean_comments(src: str) -> str:
    """
    Fail-closed lexer-aware Lean comment stripper preserving exact line numbers.

    - Handles `--` line comments and nested `/- ... -/` block comments.
    - Rejects ALL guillemet identifiers `«...»`, raw strings (`r#*"`), macro/interpolated string
      prefix syntax (`... ! "..."`, with or without whitespace), and `{` or `}` inside double-quoted
      string literals at depth 0 to eliminate every known comment/string lexer desync vector.
    """
    out: list[str] = []
    i = 0
    n = len(src)
    depth = 0
    while i < n:
        ch = src[i]
        if depth == 0:
            # Fail-closed on guillemet-escaped identifiers «...»
            if ch in {"«", "»"}:
                line_no = src[:i].count("\n") + 1
                raise ValueError(f"Guillemet identifier syntax `{ch}` is forbidden in audit Lean files (line {line_no})")

            # Fail-closed on Lean 4 raw strings r#"..."# (and r##"..."##, etc.)
            if ch == "r" and (i == 0 or not _is_ident_char(src[i - 1])):
                j = i + 1
                while j < n and src[j] == "#":
                    j += 1
                if j > i + 1 and j < n and src[j] == '"':
                    line_no = src[:i].count("\n") + 1
                    raise ValueError(f"Raw string literal `r#\"...\"#` forbidden in audit Lean files (line {line_no})")

            # Fail-closed on ANY `!` followed by optional whitespace and `"` (catches s!"", s! "", println! "", etc.)
            if ch == "!":
                j = i + 1
                while j < n and src[j] in {" ", "\t", "\r", "\n"}:
                    j += 1
                if j < n and src[j] == '"':
                    line_no = src[:i].count("\n") + 1
                    raise ValueError(f"Interpolated/macro string syntax `! \"...\"` forbidden in audit Lean files (line {line_no})")

            # Double-quoted string literal (forbid `{` and `}` inside strings as defense in depth)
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
                    elif c in {"{", "}"}:
                        line_no = src[:i].count("\n") + 1
                        raise ValueError(f"Brace `{c}` inside string literal forbidden in audit Lean files (line {line_no})")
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


def check_imports_allowlist(stripped: str, declared_mods: set[str], filename: str) -> str | None:
    """Enforce strict allowlist on every `import` directive: Init, Init.*, or declared package module ONLY."""
    for m in re.finditer(r"\bimport\b", stripped):
        line_no = stripped[: m.start()].count("\n") + 1
        rest = stripped[m.end() :]
        # Match the next non-whitespace token (even across a newline)
        tok_m = re.match(r"\s+([A-Za-z_][A-Za-z0-9_.]*)", rest)
        if not tok_m:
            return f"Malformed `import` directive in {filename}:{line_no}"
        target = tok_m.group(1)
        if not (target == "Init" or target.startswith("Init.") or target in declared_mods):
            return (
                f"Disallowed `import {target}` in {filename}:{line_no} "
                f"(allowed: Init, Init.*, or declared package modules {sorted(declared_mods)})"
            )
    return None


def check_attributes_balanced(stripped: str, filename: str) -> str | None:
    """Scan every `@[...]` and `attribute [...]` with balanced bracket tracking to reject dangerous attributes."""
    for m in re.finditer(r"@\[|\battribute\s*\[", stripped):
        line_no = stripped[: m.start()].count("\n") + 1
        start = m.end()
        depth = 1
        i = start
        n = len(stripped)
        while i < n and depth > 0:
            if stripped[i] == "[":
                depth += 1
            elif stripped[i] == "]":
                depth -= 1
            i += 1
        if depth != 0:
            return f"Unterminated attribute bracket in {filename}:{line_no}"
        body = stripped[start : i - 1]
        for tok in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", body):
            if tok in BANNED_ATTR_TOKENS or tok.startswith("builtin_"):
                return f"Disallowed attribute token `{tok}` in {filename}:{line_no}"
    return None


def check_audits_tree_hygiene(repo_root: Path, audits_dir: Path) -> str | None:
    """Reject symlinks, stray top-level audits/*.lean, hidden dot-dir .lean files, and tracked .lake/."""
    for dirpath, dirnames, filenames in os.walk(audits_dir, followlinks=False):
        dp = Path(dirpath)
        for dname in list(dirnames):
            full_d = dp / dname
            if full_d.is_symlink():
                return f"Forbidden symlink directory under audits/: {full_d.relative_to(repo_root)}"
            if dname == ".lake":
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
        if not isinstance(mf, dict):
            return [], f"{pkg_dir.name}/lake-manifest.json must be a JSON object."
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
    if not isinstance(pkg_name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", pkg_name) or ".." in pkg_name:
        return [], f"{pkg_dir.name}/lakefile.toml invalid package name: {pkg_name!r}"
    if "version" in cfg:
        pkg_ver = cfg["version"]
        if not isinstance(pkg_ver, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", pkg_ver) or ".." in pkg_ver:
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
        if name.lower() in RESERVED_STDLIB_ROOTS:
            return [], f"{pkg_dir.name}/lakefile.toml lean_lib name {name!r} shadows reserved stdlib root."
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


def verify_post_build_oleans(pkg_dir: Path, declared_mods: set[str]) -> str | None:
    """Verify every built .olean* artifact under .lake/build/lib/lean belongs strictly to a declared module."""
    olean_root = pkg_dir / ".lake" / "build" / "lib" / "lean"
    if not olean_root.is_dir():
        return f"Expected build output directory missing: {olean_root}"
    seen_primary: set[str] = set()
    for dirpath, dirnames, filenames in os.walk(olean_root, followlinks=False):
        dp = Path(dirpath)
        for d in dirnames:
            if (dp / d).is_symlink():
                return f"Forbidden symlink inside build output: {dp / d}"
        for fname in filenames:
            fp = dp / fname
            if fp.is_symlink():
                return f"Forbidden symlink inside build output: {fp}"
            if ".olean" in fname:
                rel = fp.relative_to(olean_root)
                # Strip `.olean` (plus optional `.server` / `.private` suffix)
                stem = rel.name.split(".olean", 1)[0]
                mod_parts = list(rel.parts[:-1]) + [stem]
                mod_name = ".".join(mod_parts)
                if mod_name not in declared_mods:
                    return f"Unexpected/rogue .olean artifact built for undeclared module `{mod_name}` ({rel})"
                if fname.endswith(".olean"):
                    seen_primary.add(mod_name)
    missing = declared_mods - seen_primary
    if missing:
        return f"Missing expected compiled .olean for declared module(s): {sorted(missing)}"
    return None


def build_isolated_kernel_audit_script(mod_names: list[str], pkg_olean_dir: Path) -> str:
    """
    Generate an ISOLATED Lean 4 kernel/environment inspector.

    SECURITY INVARIANTS:
      - Invoked directly via `lean --stdin` with `LEAN_PATH` cleared (NEVER `lake env`), so
        `import Lean` resolves strictly from the trusted Lean sysroot.
      - Sets `searchPathRef` with `getBuiltinSearchPath` FIRST and `pkg_olean_dir` LAST.
      - Loads compiled `.olean`s strictly as inert data with `loadExts := false`.
      - Checks `modData.isModule == false` on EVERY package module.
    """
    import_entries = ", ".join(f"{{ module := `{m} }}" for m in mod_names)
    mod_list = ", ".join(f"`{m}" for m in mod_names)
    escaped_dir = str(pkg_olean_dir).replace("\\", "\\\\").replace('"', '\\"')
    return f"""import Lean

open Lean in
#eval show IO Unit from do
  let sysroot ← findSysroot
  let builtinPaths ← getBuiltinSearchPath sysroot
  searchPathRef.set (builtinPaths ++ [System.FilePath.mk "{escaped_dir}"])
  let mods : List Name := [{mod_list}]
  let env ← importModules #[{import_entries}] {{}} (loadExts := false)

  -- 1. Enforce strict import allowlist across the entire transitive module graph
  for mName in env.header.moduleNames do
    let isInit := mName == `Init || mName.getRoot == `Init
    let isPkg := mods.contains mName
    if !isInit && !isPkg then
      throw <| IO.userError s!"DISALLOWED_IMPORT {{mName}}"

  -- 2. Inspect EVERY package module header and EVERY constant declared in it
  let allowed : List Name := [`propext, `Classical.choice, `Quot.sound]
  let mut totalConsts : Nat := 0
  let mut totalThms : Nat := 0
  for modName in mods do
    let some idx := env.getModuleIdx? modName
      | throw <| IO.userError s!"MODULE_NOT_FOUND {{modName}}"
    let modData := env.header.moduleData[idx.toNat]!
    if modData.isModule then
      throw <| IO.userError s!"DISALLOWED_MODULE_SYSTEM {{modName}}"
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

    # First pass: collect and validate all module names before checking imports
    file_mods: list[tuple[Path, str]] = []
    for lf in lean_files:
        rel = lf.relative_to(pkg_dir).with_suffix("")
        if not rel.parts or rel.parts[0] not in lib_names:
            print(
                f"  ERROR: Lean source {lf.relative_to(pkg_dir)} is outside declared lean_lib roots {lib_names}.",
                file=sys.stderr,
            )
            return 1
        if rel.parts[0].lower() in RESERVED_STDLIB_ROOTS:
            print(f"  ERROR: Module root {rel.parts[0]!r} shadows reserved stdlib root.", file=sys.stderr)
            return 1
        mod_name = ".".join(rel.parts)
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z][A-Za-z0-9_]*)*", mod_name):
            print(f"  ERROR: Invalid Lean module name: {mod_name!r}", file=sys.stderr)
            return 1
        file_mods.append((lf, mod_name))

    all_imports = [m for _, m in file_mods]
    declared_mods = set(all_imports)

    # Second pass: fail-closed static scan (comments/strings, banned tokens, import allowlist, attributes)
    for lf, _ in file_mods:
        raw = lf.read_text(encoding="utf-8")
        try:
            stripped = strip_lean_comments(raw)
        except ValueError as exc:
            print(f"  ERROR: {lf.name}: {exc}", file=sys.stderr)
            return 1

        imp_err = check_imports_allowlist(stripped, declared_mods, lf.name)
        if imp_err:
            print(f"  ERROR: {imp_err}", file=sys.stderr)
            return 1

        attr_err = check_attributes_balanced(stripped, lf.name)
        if attr_err:
            print(f"  ERROR: {attr_err}", file=sys.stderr)
            return 1

        for pattern, label in BANNED_PATTERNS:
            for m in re.finditer(pattern, stripped, flags=re.MULTILINE):
                line_no = stripped[: m.start()].count("\n") + 1
                print(f"  ERROR: Banned construct `{label}` in {lf.name}:{line_no}", file=sys.stderr)
                return 1

    # 1. Clean .lake/ before building so forged/stale .olean caches can NEVER bypass typechecking
    lake_dir = pkg_dir / ".lake"
    if lake_dir.exists():
        shutil.rmtree(lake_dir)

    build = subprocess.run(["lake", "build"], cwd=pkg_dir, capture_output=True, text=True)
    if build.returncode != 0:
        print(build.stdout)
        print(build.stderr, file=sys.stderr)
        return build.returncode

    # 2. Strict post-build .olean* whitelist check
    olean_err = verify_post_build_oleans(pkg_dir, declared_mods)
    if olean_err:
        print(f"  ERROR: {olean_err}", file=sys.stderr)
        return 1

    # Clean environment with LEAN_PATH stripped so trusted Lean resolves strictly from sysroot
    clean_env = {k: v for k, v in os.environ.items() if k != "LEAN_PATH"}
    sysroot_proc = subprocess.run(
        ["lean", "--print-prefix"],
        cwd=pkg_dir,
        env=clean_env,
        capture_output=True,
        text=True,
    )
    if sysroot_proc.returncode != 0 or not sysroot_proc.stdout.strip():
        print(f"  ERROR: Could not resolve Lean sysroot: {sysroot_proc.stderr}", file=sys.stderr)
        return 1
    sysroot = Path(sysroot_proc.stdout.strip())
    pkg_olean_dir = (pkg_dir / ".lake" / "build" / "lib" / "lean").resolve()

    # 3. Isolated kernel/environment inspection (`lean --stdin`, NO `lake env`, sysroot FIRST)
    audit_script = build_isolated_kernel_audit_script(all_imports, pkg_olean_dir)
    ax_proc = subprocess.run(
        ["lean", "--stdin"],
        cwd=pkg_dir,
        env=clean_env,
        input=audit_script,
        capture_output=True,
        text=True,
    )
    if ax_proc.returncode != 0:
        print(ax_proc.stdout)
        print(ax_proc.stderr, file=sys.stderr)
        return ax_proc.returncode
    if ax_proc.stderr.strip():
        print(f"  ERROR: Unexpected stderr during isolated kernel audit:\n{ax_proc.stderr}", file=sys.stderr)
        return 1

    m = re.fullmatch(r"ISOLATED_AXIOM_AUDIT_OK consts=(\d+) thms=(\d+)", ax_proc.stdout.strip())
    if not m:
        print(f"  ERROR: Unexpected isolated kernel audit output:\n{ax_proc.stdout}", file=sys.stderr)
        return 1

    # 4. Official bundled kernel proof-term replay via `leanchecker` (sysroot FIRST in LEAN_PATH)
    leanchecker = sysroot / "bin" / "leanchecker"
    if not leanchecker.is_file():
        print(f"  ERROR: Bundled leanchecker binary missing at {leanchecker}", file=sys.stderr)
        return 1
    checker_env = dict(clean_env)
    checker_env["LEAN_PATH"] = f"{sysroot / 'lib' / 'lean'}{os.pathsep}{pkg_olean_dir}"
    for mod_name in all_imports:
        chk = subprocess.run(
            [str(leanchecker), mod_name],
            cwd=pkg_dir,
            env=checker_env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
        )
        if chk.returncode != 0 or chk.stderr.strip():
            print(f"  ERROR: leanchecker failed on module {mod_name}:", file=sys.stderr)
            if chk.stdout:
                print(chk.stdout, file=sys.stderr)
            if chk.stderr:
                print(chk.stderr, file=sys.stderr)
            return chk.returncode or 1

    total_consts, total_thms = int(m.group(1)), int(m.group(2))
    print(
        f"  [PASS] {pkg_dir.name}: {total_thms} theorems ({total_consts} total constants) "
        f"isolated-kernel + leanchecker replayed (loadExts=false, Init-only imports), 0 warnings, "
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
