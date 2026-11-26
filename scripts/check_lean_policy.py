#!/usr/bin/env python3
"""
Deterministic Lean 4 policy checker for solvequantumgravity.com (Layer 1 CI Gate).

Enforces across EVERY Lean package under `audits/*/`:
  1. Exact pinned `lean-toolchain` (`leanprover/lean4:v4.36.0`).
  2. No `lakefile.lean`; strict `tomllib`-validated `lakefile.toml` schema allowlist
     (forbids remote `require`, `lean_exe`, `extern_lib`, `precompileModules`, `srcDir`, hooks;
     requires `defaultTargets` to cover every `lean_lib` and exact
     `moreLeanArgs = ["-DwarningAsError=true"]`).
  3. Lexer-aware comment stripping (tracks string literals, char literals, and `«...»` identifiers
     so `"/-"` / `"--"` inside strings cannot blind the static scanner) + static ban on cheats,
     compiler/option overrides, and metaprogramming constructs.
  4. Clean `lake build` with `-DwarningAsError=true`.
  5. Kernel-level axiom inspection via `Lean.CollectAxioms.collect` over EVERY constant in EVERY
     module of the package (`theorem`, `lemma`, `private theorem`, `@[simp]`, `def`, `instance`,
     Unicode names), enforcing the strict allowlist `{propext, Classical.choice, Quot.sound}` ONLY.
"""

from __future__ import annotations

import re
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
    (r"\brun_cmd\b", "run_cmd"),
    (r"\bunsafe\b", "unsafe"),
    (r"\bimplemented_by\b", "implemented_by"),
    (r"\bextern\b", "extern"),
    (r"\bopaque\b", "opaque"),
    (r"\bcsimp\b", "csimp"),
    (r"\bset_option\b", "set_option"),
    (r"^\s*import\s+Lean\b", "import Lean"),
]


def _is_ident_char(ch: str) -> bool:
    return ch.isalnum() or ch in {"_", "'", "?"}


def strip_lean_comments(src: str) -> str:
    """
    Lexer-aware Lean comment stripper preserving line numbers.

    Tracks double-quoted string literals (with escapes), single-quoted char literals
    (distinguished from primed identifiers like `k'`), and guillemet identifiers (`«...»`)
    at depth 0 so `"/-"` or `"--"` inside literals cannot hide subsequent code.
    Raises ValueError on unterminated strings, guillemets, or block comments.
    """
    out: list[str] = []
    i = 0
    n = len(src)
    depth = 0
    while i < n:
        ch = src[i]
        if depth == 0:
            # Double-quoted string literal
            if ch == '"':
                out.append('"')
                i += 1
                closed = False
                while i < n:
                    c = src[i]
                    if c == "\\" and i + 1 < n:
                        out.append("  ")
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

            # Guillemet-escaped identifier «...» (may contain spaces/punctuation)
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


def validate_lakefile_and_toolchain(pkg_dir: Path) -> tuple[list[str], str | None]:
    """Validate pinned lean-toolchain and strict declarative lakefile.toml allowlist."""
    if (pkg_dir / "lakefile.lean").exists():
        return [], f"{pkg_dir.name}/lakefile.lean is forbidden; use declarative lakefile.toml."

    tc_path = pkg_dir / "lean-toolchain"
    if not tc_path.is_file():
        return [], f"{pkg_dir.name} missing lean-toolchain (required: {PINNED_TOOLCHAIN})."
    tc_val = tc_path.read_text(encoding="utf-8").strip()
    if tc_val != PINNED_TOOLCHAIN:
        return [], f"{pkg_dir.name}/lean-toolchain must equal {PINNED_TOOLCHAIN!r}, got {tc_val!r}."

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


def build_kernel_axiom_audit_script(mod_names: list[str]) -> str:
    """Generate a trusted Lean 4 kernel inspector checking EVERY constant in EVERY module."""
    imports = "\n".join(["import Lean"] + [f"import {m}" for m in mod_names])
    mod_list = ", ".join(f"`{m}" for m in mod_names)
    return f"""{imports}

open Lean in
#eval show CoreM Unit from do
  let env ← getEnv
  let mods : List Name := [{mod_list}]
  let allowed : List Name := [`propext, `Classical.choice, `Quot.sound]
  let mut totalConsts : Nat := 0
  let mut totalThms : Nat := 0
  for modName in mods do
    let some idx := env.getModuleIdx? modName
      | throwError s!"MODULE_NOT_FOUND {{modName}}"
    let modData := env.header.moduleData[idx.toNat]!
    for c in modData.constNames do
      let axs ← collectAxioms c
      for ax in axs do
        if !allowed.contains ax then
          throwError s!"DISALLOWED_AXIOM {{c}} uses {{ax}}"
      totalConsts := totalConsts + 1
      if let some (.thmInfo _) := env.find? c then
        totalThms := totalThms + 1
  if totalThms == 0 then
    throwError "NO_THEOREMS_DECLARED"
  IO.println s!"AXIOM_AUDIT_OK consts={{totalConsts}} thms={{totalThms}}"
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

    # 1. Build with lake (-DwarningAsError=true enforced by validated lakefile.toml)
    build = subprocess.run(["lake", "build"], cwd=pkg_dir, capture_output=True, text=True)
    if build.returncode != 0:
        print(build.stdout)
        print(build.stderr, file=sys.stderr)
        return build.returncode

    # 2. Kernel-level axiom inspection over EVERY constant in EVERY module
    audit_script = build_kernel_axiom_audit_script(all_imports)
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

    m = re.search(r"AXIOM_AUDIT_OK consts=(\d+) thms=(\d+)", ax_proc.stdout)
    if not m:
        print(f"  ERROR: Unexpected kernel axiom audit output:\n{ax_proc.stdout}", file=sys.stderr)
        return 1

    total_consts, total_thms = int(m.group(1)), int(m.group(2))
    print(
        f"  [PASS] {pkg_dir.name}: {total_thms} theorems ({total_consts} total constants) kernel-checked, "
        f"0 warnings, standard axioms only {sorted(ALLOWED_AXIOMS)}."
    )
    return 0


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    audits_dir = repo_root / "audits"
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
