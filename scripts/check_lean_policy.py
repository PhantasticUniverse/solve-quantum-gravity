#!/usr/bin/env python3
"""
Deterministic Lean 4 policy checker for solvequantumgravity.com (Layer 1 CI Gate).

Defense-in-depth stages enforced across EVERY Lean package under `audits/*/`:
  1. Tree hygiene: zero symlinks anywhere under `audits/`, zero stray top-level `audits/*.lean`,
     zero `.lean` files hidden inside dot-directories (e.g., `.lake/`), and zero git-tracked build
     caches (`.lake/`, `.olean*`, `.ilean`, `.trace`, `.hash`, `.ir*`).
  2. Exact pinned `lean-toolchain` (`leanprover/lean4:v4.36.0`), no `lakefile.lean`, strict
     `tomllib`-validated `lakefile.toml` schema allowlist (forbids remote `[[require]]`, `lean_exe`,
     `extern_lib`, `precompileModules`, `srcDir`, hooks, ALL 10 Lean 4.36.0 sysroot roots; requires
     exact `moreLeanArgs = ["-DwarningAsError=true"]`), and `lake-manifest.json` check if present.
  3. Layer A — Fail-closed Python lexer-aware static scan handling 3-char `/--` & `/-!` openers
     (rejecting `/--/`), guillemets `«...»`, raw strings `r#*"` (0 or more `#`s), `'!` / non-ASCII
     identifier-char literal ambiguities, interpolated/macro strings (`! "..."` both raw and
     comment-stripped), `{`/`}` inside strings, non-allowlisted `import` targets, strict proof-only
     attribute allowlist, and banned constructs (`#eval`, `#guard`, `#reduce`, `#exit`, `idbg`,
     `meta`, `simproc*`, `binder_predicate`, `unlock_limits`, etc.).
  4. Layer B — **Pre-build Lean 4.36.0 native CST allowlist (`lean --stdin`, `LEAN_PATH` cleared,
     zero user imports, zero elaboration of user code):** Parses every `.lean` source file using
     Lean 4.36.0's OWN `Lean.Parser.parseHeader` + `Lean.Parser.parseCommand` (stopping strictly at
     `Lean.Parser.Command.eoi`, NOT `isTerminalCommand`, so `#exit` is caught), structurally
     eliminating any possible lexer desync between static scanning and Lean 4.36.0. Enforces zero
     parse errors, zero `module`/`prelude` headers, strict `Init`/`Init.*`/package imports, a strict
     top-level command allowlist, zero `unsafe`/`partial`/`meta` declaration modifiers, strict
     attribute allowlist, and recursive CST rejection of banned syntax/identifiers anywhere inside
     terms or tactics.
  5. Clean rebuild from scratch (wipes `.lake/` before `lake build`), rejecting non-zero exit OR
     any `warning:` emitted on `lake build` stdout/stderr, followed by a strict post-build `.olean*`
     filesystem whitelist.
  6. **Isolated kernel/environment audit (NEVER run under `lake env`):** Runs `lean --stdin`
     directly with `LEAN_PATH` cleared, appends `.lake/build/lib/lean` AFTER `getBuiltinSearchPath`,
     loads compiled `.olean`s strictly as inert data with `loadExts := false`, checks
     `modData.isModule == false`, enforces a strict **`modData.entries` environment-extension
     allowlist**, enforces `Init`/`Init.*`/package-only transitive imports, rejects `.axiomInfo`/
     `.opaqueInfo`/`isUnsafe`, checks `Lean.collectAxioms` on EVERY constant against
     `{propext, Classical.choice, Quot.sound}`, and exports exact compiled `.thmInfo` theorem names.
  7. **Independent kernel proof-term replay:** Runs bundled `<sysroot>/bin/leanchecker` on every
     declared module with sysroot FIRST in `LEAN_PATH`.
  8. **Compiled `.olean` `.thmInfo` witness binding:** Cross-checks every `"lean"` entry in
     `campaigns/*/claims.json` `layer1_witnesses` directly against the kernel-verified `.thmInfo`
     theorem set of that exact `.lean` file's compiled module (preventing source-regex spoofing).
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
PINNED_LEAN_VERSION = PINNED_TOOLCHAIN.split(":v", 1)[1]
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
ALLOWED_LAKE_TOP_KEYS = {"name", "version", "defaultTargets", "lean_lib"}
ALLOWED_LIB_KEYS = {"name", "moreLeanArgs"}
RESERVED_STDLIB_ROOTS = {
    "init",
    "lean",
    "std",
    "lake",
    "leanpkg",
    "lakemain",
    "leanchecker",
    "leanexport",
    "leanir",
    "leanc",
}

# Strict allowlist of benign proof-only attribute names permitted inside @[...] or attribute [...]
# Every listed attribute exists in core Init-only Lean 4.36.0 and its emitted extension is in ALLOWED_ENV_EXTENSIONS.
ALLOWED_ATTR_NAMES = {
    "simp",
    "ext",
    "refl",
    "symm",
    "reducible",
    "irreducible",
}

# Strict allowlist of safe core deriving classes permitted in pre-build CST `deriving ...` clauses
# (excludes meta/unsafe handlers like `TypeName` before `lake build` ever elaborates them).
ALLOWED_DERIVING_CLASSES = [
    "BEq",
    "DecidableEq",
    "Hashable",
    "Inhabited",
    "Nonempty",
    "Ord",
    "Repr",
]

# Strict allowlist of benign Lean 4.36.0 core environment extensions in modData.entries.
# Explicitly excludes parserExtension, macroAttribute, appUnexpanderAttribute, delabAttribute,
# externAttr, csimpAttr, exportAttr, initAttr, metaExt, elab/simproc/tactic/rpc/widget exts.
# Note: `Lean.Compiler.implementedByAttr` is NOT generally allowlisted; it is accepted ONLY
# in the isolated audit when its entry count is bounded by compiler-generated `*.ctorIdx._impl`
# declarations emitted by Lean 4.36.0's own `inductive` elaborator (user `@[implemented_by]`
# remains blocked in both Layer A and Layer B CST).
ALLOWED_ENV_EXTENSIONS = [
    "Lean.protectedExt",
    "Lean.noncomputableExt",
    "_private.Lean.Namespace.0.Lean.namespacesExt",
    "Lean.auxRecExt",
    "_private.Lean.AuxRecursor.0.Lean.sparseCasesOnExt",
    "_private.Lean.Meta.Constructions.SparseCasesOn.0.Lean.Meta.sparseCasesOnInfoExt",
    "Lean.noConfusionExt",
    "Lean.Elab.Term.elabAsElim",
    "Lean.declRangeExt",
    "Lean.docStringExt",
    "_private.Lean.DocString.Extension.0.Lean.moduleDocExt",
    "reducibilityCore",
    "recExt",
    "Lean.Compiler.inlineAttrs",
    "_private.Lean.Util.CollectAxioms.0.Lean.exportedAxiomsExt",
    "Lean.projectionFnInfoExt",
    "_private.Lean.Structure.0.Lean.structureExt",
    "_private.Lean.Compiler.ModPkgExt.0.Lean.modPkgExt",
    "Lean.Meta.Match.Extension.extension",
    "Lean.classExtension",
    "Lean.Meta.instanceExtension",
    "Lean.IR.declMapExt",
    "_private.Lean.ExtraModUses.0.Lean.extraModUses",
    "_private.Lean.Compiler.LCNF.MonoTypes.0.Lean.Compiler.LCNF.trivialStructureInfoExt",
    "Lean.Compiler.LCNF.monoTypeExt",
    "Lean.Compiler.LCNF.baseExt",
    "Lean.Compiler.LCNF.monoExt",
    "Lean.Compiler.LCNF.impureSigExt",
    "_private.Lean.Compiler.LCNF.ToImpureType.0.Lean.Compiler.LCNF.impureTypeExt",
    "_private.Lean.Compiler.LCNF.ToImpureType.0.Lean.Compiler.LCNF.impureTrivialStructureInfoExt",
    "_private.Lean.Compiler.LCNF.ToImpureType.0.Lean.Compiler.LCNF.ctorLayoutExt",
    "Lean.Compiler.LCNF.specExtension",
    "_private.Lean.Compiler.LCNF.Specialize.0.Lean.Compiler.LCNF.Specialize.specCacheExt",
    "Lean.Compiler.LCNF.UnreachableBranches.functionSummariesExt",
    "Lean.deprecatedModuleExt",
    "Lean.defeqAttr",
    "Lean.backwardDefeqAttr",
    "Lean.Meta.simpExtension",
    "Lean.Meta.completionBlackListExt",
    "Lean.Elab.Structural.eqnInfoExt",
    "Lean.Elab.WF.eqnInfoExt",
    "Lean.Meta.Grind.grindExt",
    "Lean.Meta.Ext.extExtension",
    "Lean.Meta.Rfl.reflExt",
    "Lean.Meta.Symm.symmExt",
    "_private.Lean.Meta.MethodSpecs.0.Lean.methodSpecsAttr",
]

# Strict allowlist of top-level Lean 4.36.0 CST command kinds permitted before `lake build`
ALLOWED_CST_TOP_COMMANDS = [
    "Lean.Parser.Command.moduleDoc",
    "Lean.Parser.Command.namespace",
    "Lean.Parser.Command.end",
    "Lean.Parser.Command.section",
    "Lean.Parser.Command.open",
    "Lean.Parser.Command.variable",
    "Lean.Parser.Command.universe",
    "Lean.Parser.Command.declaration",
    "Lean.Parser.Command.attribute",
]

# Strict allowlist of declaration kinds inside `Lean.Parser.Command.declaration`
ALLOWED_CST_DECL_KINDS = [
    "Lean.Parser.Command.definition",
    "Lean.Parser.Command.theorem",
    "Lean.Parser.Command.abbrev",
    "Lean.Parser.Command.structure",
    "Lean.Parser.Command.inductive",
    "Lean.Parser.Command.instance",
    "Lean.Parser.Command.example",
]

# Banned CST node-kind substrings (lowercased!) rejected anywhere inside the parsed syntax tree
BANNED_CST_KIND_SUBSTRS = [
    "sorry",
    "admit",
    "nativedecide",
    "dbgtrace",
    "idbg",
    "interpolatedstr",
    "set_option",
    "setoption",
    "command.eval",
    "guardcmd",
    "reducecmd",
    "runcmd",
    "runtac",
    "includestr",
    "macro",
    "syntax",
    "elab",
    "simproc",
    "notation",
    "mixfix",
    "binderpredicate",
    "command.axiom",
    "command.opaque",
    "unsafe",
    "partial",
    "command.meta",
    "command.exit",
    "initialize",
    "tactic_extension",
    "unlock_limits",
    "thrownamederror",
    "lognamederror",
    "lognamedwarning",
    "tactic.trace",
    "tracestate",
    "trace_state",
    "panic",
    "bvdecide",
    "bvcheck",
    "bvtrace",
]

# Benign Init CST node kinds whose names happen to contain a banned substring (`elab` / `notation`)
ALLOWED_CST_EXACT_KINDS = [
    "Lean.Elab.Tactic.Ext.ext",
    "Lean.Elab.Tactic.Ext.tacticExt1___",
    "Lean.Elab.Tactic.Ext.applyExtTheorem",
    "coeNotation",
    "coeFunNotation",
    "coeSortNotation",
]

# Exact CST node kinds banned anywhere in the tree (avoids substring collisions like Term.instBinder)
BANNED_CST_EXACT_KINDS = [
    "Lean.Parser.Command.in",
    "Lean.Parser.Term.in",
    "Lean.Parser.Tactic.in",
    "Lean.Parser.Tactic.sleep",
    "Lean.Parser.Term.assert",
    "Lean.Parser.Term.debugAssert",
    "Lean.Parser.Term.doAssert",
    "Lean.Parser.Term.doDebugAssert",
    "Lean.Parser.Term.unreachable",
    "Lean.Parser.Term.omission",
    "Lean.Parser.Tactic.tacticStop_",
]

# Banned identifier names rejected anywhere in CST `.ident` nodes
BANNED_CST_IDENTS = [
    "sorry",
    "sorryAx",
    "useSorry",
    "admit",
    "native_decide",
    "bv_decide",
    "bv_check",
    "bv_trace",
    "idbg",
    "dbg_trace",
    "dbgTrace",
    "dbgTraceVal",
    "dbgSleep",
    "dbgStackTrace",
    "dbgStackTraceIf",
    "dbgTraceIfShared",
    "panic",
    "panicCore",
    "panicWithPos",
    "panicWithPosWithDecl",
    "ofReduceBool",
    "ofReduceNat",
    "reduceBool",
    "reduceNat",
    "trustCompiler",
    "include_str",
    "unlock_limits",
    "throwNamedError",
    "throwNamedErrorAt",
    "logNamedError",
    "logNamedErrorAt",
    "logNamedWarning",
    "logNamedWarningAt",
]

TRACKED_BUILD_SUFFIXES = (
    ".olean",
    ".olean.private",
    ".olean.server",
    ".ilean",
    ".trace",
    ".hash",
    ".ir",
    ".ir.sig",
    ".pyc",
    ".pyo",
    ".so",
    ".pyd",
    ".dylib",
    ".dll",
    ".pth",
)

BANNED_PATTERNS = [
    (r"\bsorry\b", "sorry"),
    (r"\bsorryAx\b", "sorryAx"),
    (r"\badmit\b", "admit"),
    (r"\baxiom\b", "custom axiom declaration"),
    (r"\bnative_decide\b", "native_decide"),
    (r"\bdecide\b[^\n;]*\bnative\b", "decide +native / native config"),
    (r"\binclude_str\b", "include_str"),
    (r"\bby_elab\b", "by_elab"),
    (r"\brun_tac\b", "run_tac"),
    (r"\binitialize\b", "initialize"),
    (r"\bbuiltin_initialize\b", "builtin_initialize"),
    (r"#eval\b", "#eval"),
    (r"#guard\b", "#guard"),
    (r"#reduce\b", "#reduce"),
    (r"#exit\b", "#exit"),
    (r"\bidbg\b", "idbg"),
    (r"\bmeta\b", "meta"),
    (r"\btactic_extension\b", "tactic_extension"),
    (r"\bmacro\b", "macro"),
    (r"\bmacro_rules\b", "macro_rules"),
    (r"\bbuiltin_macro\b", "builtin_macro"),
    (r"\bsyntax\b", "syntax"),
    (r"\bbuiltin_syntax\b", "builtin_syntax"),
    (r"\bdeclare_syntax_cat\b", "declare_syntax_cat"),
    (r"\bbinder_predicate\b", "binder_predicate"),
    (r"\bunlock_limits\b", "unlock_limits"),
    (r"\belab\b", "elab"),
    (r"\belab_rules\b", "elab_rules"),
    (r"\bbuiltin_elab\b", "builtin_elab"),
    (r"\bcommand_elab\b", "command_elab"),
    (r"\bterm_elab\b", "term_elab"),
    (r"\btactic_elab\b", "tactic_elab"),
    (r"\bsimproc\b", "simproc"),
    (r"\bsimproc_decl\b", "simproc_decl"),
    (r"\bdsimproc\b", "dsimproc"),
    (r"\bdsimproc_decl\b", "dsimproc_decl"),
    (r"\bcbv_simproc\b", "cbv_simproc"),
    (r"\bbuiltin_simproc\b", "builtin_simproc"),
    (r"\bbuiltin_cbv_simproc\b", "builtin_cbv_simproc"),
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
    (r"\bdbgTrace(?:Val|IfShared)?\b", "dbgTrace*"),
    (r"\bdbgSleep\b", "dbgSleep"),
    (r"\bdbgStackTrace(?:If)?\b", "dbgStackTrace*"),
    (r"\bpanic!", "panic!"),
    (r"\bpanicCore\b", "panicCore"),
    (r"\bpanicWithPos(?:WithDecl)?\b", "panicWithPos*"),
    (r"\bassert!", "assert!"),
    (r"\bdebug_assert!", "debug_assert!"),
    (r"\bunreachable!", "unreachable!"),
    (r"\bbv_(?:decide|check|trace)\b", "bv_decide/bv_check/bv_trace"),
    (r"\bsleep\s+\d", "sleep tactic"),
    (r"\b(?:ofReduceBool|ofReduceNat|reduceBool|reduceNat|trustCompiler)\b", "native reduction/compiler axiom"),
    (r"\bprintln!", "println!"),
    (r"\bthrowNamedError(?:At)?\b", "throwNamedError(At)"),
    (r"\blogNamedError(?:At)?\b", "logNamedError(At)"),
    (r"\blogNamedWarning(?:At)?\b", "logNamedWarning(At)"),
]


def _is_ident_char(ch: str) -> bool:
    """Match ASCII Lean identifier continuation characters (including `!` and `?`) and non-ASCII word chars."""
    return ch.isalnum() or ch in {"_", "'", "?", "!"} or not ch.isascii()


_NUM_LITERAL_END_RE = re.compile(
    r"(?:^|[^A-Za-z0-9_'?!])(?:0[xX][0-9a-fA-F_]+|0[bB][01_]+|0[oO][0-7_]+|[0-9][0-9_]*)$"
)
ALLOWED_MANIFEST_KEYS = {"version", "packagesDir", "packages", "name", "lakeDir", "fixedToolchain"}


def _preceded_by_number_literal(src: str, idx: int) -> bool:
    """Return True if `idx` immediately follows a standalone numeric literal (decimal, hex, binary, octal), e.g. `0'\"'` or `0x1'\"'`."""
    if idx <= 0:
        return False
    prev = src[idx - 1]
    if not (prev.isdigit() or prev in "abcdefABCDEF_"):
        return False
    window = src[max(0, idx - 128) : idx]
    return bool(_NUM_LITERAL_END_RE.search(window))


def _run_lean_tool(
    cmd: list[str],
    *,
    cwd: Path,
    env: dict[str, str],
    timeout: int,
    input_text: str | None = None,
    stdin_devnull: bool = False,
) -> tuple[subprocess.CompletedProcess[str] | None, str | None]:
    """Run an external Lean/Lake tool with explicit timeout and clean missing-binary reporting."""
    kwargs: dict[str, object] = {
        "cwd": cwd,
        "env": env,
        "capture_output": True,
        "text": True,
        "timeout": timeout,
    }
    if input_text is not None:
        kwargs["input"] = input_text
    elif stdin_devnull:
        kwargs["stdin"] = subprocess.DEVNULL
    try:
        proc = subprocess.run(cmd, **kwargs)  # type: ignore[arg-type]
    except FileNotFoundError:
        return (
            None,
            f"Required Lean tool `{cmd[0]}` not found on PATH. "
            f"Install pinned {PINNED_TOOLCHAIN} via SHA-256-verified elan (see README.md or /join.txt).",
        )
    except subprocess.TimeoutExpired:
        return None, f"Lean tool `{cmd[0]}` timed out after {timeout}s in {cwd.name}."
    return proc, None


def strip_lean_comments(src: str) -> str:
    """
    Fail-closed lexer-aware Lean comment stripper preserving exact line numbers.

    - Handles `--` line comments, 3-character `/--` (when not `/---`) and `/-!` doc-comment
      openers, and nested `/- ... -/` block comments.
    - Explicitly rejects ambiguous `/--/` sequences at depth 0 (preventing doc-comment lexer desync).
    - Rejects ALL guillemet identifiers `«...»`, raw strings with ZERO OR MORE `#`s (`r"..."`,
      `r#"..."#`, etc.), macro/interpolated string prefix syntax (`! "..."`), `{` or `}` inside
      double-quoted string literals, and ambiguous `'` immediately after `!` or non-ASCII characters.
    """
    out: list[str] = []
    i = 0
    n = len(src)
    depth = 0
    for bidx, bch in enumerate(src):
        if bch in "\u061c\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069":
            line_no = src[:bidx].count("\n") + 1
            raise ValueError(
                f"Unicode bidirectional control character U+{ord(bch):04X} forbidden in audit Lean files (line {line_no})"
            )
    while i < n:
        ch = src[i]
        if depth == 0:
            # Fail-closed on guillemet-escaped identifiers «...»
            if ch in {"«", "»"}:
                line_no = src[:i].count("\n") + 1
                raise ValueError(f"Guillemet identifier syntax `{ch}` is forbidden in audit Lean files (line {line_no})")

            # Fail-closed unconditionally on Lean 4 raw strings with ZERO or more `#`s: r"...", r#"..."#, etc.
            if ch == "r":
                j = i + 1
                while j < n and src[j] == "#":
                    j += 1
                if j >= i + 1 and j < n and src[j] == '"':
                    line_no = src[:i].count("\n") + 1
                    raise ValueError(f"Raw string literal `r#*\"...\"` forbidden in audit Lean files (line {line_no})")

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

            # Character literal: fail-closed if `'` immediately follows `!`, non-ASCII char, or standalone numeric literal
            # (prevents any Lean.isIdRest vs char-literal lexer desync such as `a!'+'"'` or `0'"'`).
            if ch == "'":
                if i > 0 and (src[i - 1] == "!" or not src[i - 1].isascii() or _preceded_by_number_literal(src, i)):
                    line_no = src[:i].count("\n") + 1
                    raise ValueError(
                        f"Ambiguous apostrophe immediately after `{src[i - 1]}` forbidden in audit Lean files (line {line_no})"
                    )
                if i == 0 or not _is_ident_char(src[i - 1]):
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

            # Fail-closed on `/--/` (3-char doc-comment opener in Lean 4 that desyncs 2-char scanners)
            if src[i : i + 4] == "/--/":
                line_no = src[:i].count("\n") + 1
                raise ValueError(f"Ambiguous doc-comment sequence `/--/` forbidden in audit Lean files (line {line_no})")

            # 3-character Lean 4 doc-comment openers: `/--` (when not `/---`) and `/-!`
            if src[i : i + 3] == "/--" and src[i + 3 : i + 4] != "-":
                depth = 1
                i += 3
                continue
            if src[i : i + 3] == "/-!":
                depth = 1
                i += 3
                continue

            # Standard 2-character block comment start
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
    stripped = "".join(out)
    # Also reject `!` followed by `"` after comments are stripped (catches `s! /- c -/ "..."`)
    bang_m = re.search(r"!\s*\"", stripped)
    if bang_m:
        line_no = stripped[: bang_m.start()].count("\n") + 1
        raise ValueError(f"Interpolated/macro string syntax `! \"...\"` (post-comment-strip) forbidden (line {line_no})")
    return stripped


def check_imports_allowlist(stripped: str, declared_mods: set[str], filename: str) -> str | None:
    """Enforce strict allowlist on every `import` directive: Init, Init.*, or declared package module ONLY."""
    for m in re.finditer(r"\bimport\b", stripped):
        line_no = stripped[: m.start()].count("\n") + 1
        rest = stripped[m.end() :]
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


def _split_top_level_commas(body: str) -> list[str]:
    """Split an attribute body on top-level commas (outside nested [...], (...), {...})."""
    items: list[str] = []
    buf: list[str] = []
    b_depth = p_depth = c_depth = 0
    for ch in body:
        if ch == "[":
            b_depth += 1
        elif ch == "]":
            b_depth = max(0, b_depth - 1)
        elif ch == "(":
            p_depth += 1
        elif ch == ")":
            p_depth = max(0, p_depth - 1)
        elif ch == "{":
            c_depth += 1
        elif ch == "}":
            c_depth = max(0, c_depth - 1)
        if ch == "," and b_depth == 0 and p_depth == 0 and c_depth == 0:
            items.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    if buf:
        items.append("".join(buf).strip())
    return [it for it in items if it]


def check_attributes_allowlist(stripped: str, filename: str) -> str | None:
    """
    Scan every `@[...]` and `attribute [...]` with balanced bracket tracking and enforce a
    strict ALLOWLIST of benign proof-only attribute names (`ALLOWED_ATTR_NAMES`).
    """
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
        body = stripped[start : i - 1].strip()
        if not body:
            return f"Empty attribute bracket in {filename}:{line_no}"
        for item in _split_top_level_commas(body):
            attr_m = re.match(r"^-?\s*([A-Za-z_][A-Za-z0-9_.]*)", item)
            if not attr_m:
                return f"Unrecognized attribute syntax `{item}` in {filename}:{line_no}"
            attr_name = attr_m.group(1)
            if attr_name not in ALLOWED_ATTR_NAMES:
                return (
                    f"Disallowed attribute `{attr_name}` in {filename}:{line_no} "
                    f"(allowed proof attributes: {sorted(ALLOWED_ATTR_NAMES)})"
                )
    return None


def _lean_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def build_prebuild_cst_gate_script(file_paths: list[Path], declared_mods: list[str]) -> str:
    """
    Build a pure, non-elaborating Lean 4.36.0 CST parser gate run BEFORE `lake build`.

    Uses Lean 4.36.0's own `Lean.Parser.parseHeader` + `Lean.Parser.parseCommand` with `LEAN_PATH`
    cleared (zero user imports, zero user code elaboration). Stops strictly on
    `Lean.Parser.Command.eoi` (catching `#exit`), and enforces allowlists over headers, top-level
    commands, declaration kinds, modifiers, attributes, and nested syntax/identifiers.
    """
    files_lean = ", ".join(_lean_str(str(p.resolve())) for p in file_paths)
    mods_lean = ", ".join(_lean_str(m) for m in declared_mods)
    top_lean = ", ".join(_lean_str(k) for k in ALLOWED_CST_TOP_COMMANDS)
    decl_lean = ", ".join(_lean_str(k) for k in ALLOWED_CST_DECL_KINDS)
    attrs_lean = ", ".join(_lean_str(a) for a in sorted(ALLOWED_ATTR_NAMES))
    deriving_lean = ", ".join(_lean_str(d) for d in ALLOWED_DERIVING_CLASSES)
    banned_kinds_lean = ", ".join(_lean_str(s) for s in BANNED_CST_KIND_SUBSTRS)
    allowed_exact_lean = ", ".join(_lean_str(s) for s in ALLOWED_CST_EXACT_KINDS)
    banned_exact_lean = ", ".join(_lean_str(s) for s in BANNED_CST_EXACT_KINDS)
    banned_idents_lean = ", ".join(_lean_str(s) for s in BANNED_CST_IDENTS)

    return f"""import Lean

open Lean Elab Command in
run_cmd do
  let env ← getEnv
  liftIO <| show IO Unit from do
    let pmctx : Parser.ParserModuleContext := {{ env := env, options := {{}} }}
    let files : List String := [{files_lean}]
    let pkgMods : List String := [{mods_lean}]
    let allowedTop : List String := [{top_lean}]
    let allowedDecl : List String := [{decl_lean}]
    let allowedAttrs : List String := [{attrs_lean}]
    let allowedDeriving : List String := [{deriving_lean}]
    let bannedKindSubstrs : List String := [{banned_kinds_lean}]
    let allowedExactKinds : List String := [{allowed_exact_lean}]
    let bannedExactKinds : List String := [{banned_exact_lean}]
    let bannedIdents : List String := [{banned_idents_lean}]

    let hasSubstr (s sub : String) : Bool := (s.splitOn sub).length > 1

    let rec firstAtomOrIdent : Syntax → Option String
      | .atom _ val => some val
      | .ident _ _ val _ => some val.toString
      | .node _ _ args =>
        args.foldl (fun acc c => match acc with | some _ => acc | none => firstAtomOrIdent c) none
      | _ => none

    let rec hasAtom (target : String) : Syntax → Bool
      | .atom _ val => val == target
      | .node _ _ args => args.any (hasAtom target)
      | _ => false

    let rec walkCheck (fname : String) (stx : Syntax) : IO Unit := do
      match stx with
      | .ident _ _ val _ =>
        let s := val.toString
        let tail := (s.splitOn ".").getLast!
        if bannedIdents.contains s || bannedIdents.contains tail then
          throw <| IO.userError s!"CST_BANNED_IDENT {{fname}} {{s}}"
      | .node _ k args =>
        let ks := k.toString
        let kl := ks.toLower
        if bannedExactKinds.contains ks then
          throw <| IO.userError s!"CST_BANNED_SYNTAX {{fname}} {{ks}}"
        if !allowedExactKinds.contains ks then
          for bad in bannedKindSubstrs do
            if hasSubstr kl bad then
              throw <| IO.userError s!"CST_BANNED_SYNTAX {{fname}} {{ks}}"
        if ks == "Lean.Parser.Command.sectionHeader" && hasAtom "meta" stx then
          throw <| IO.userError s!"CST_BANNED_SYNTAX {{fname}} meta_section"
        if ks == "Lean.Parser.Tactic.decide" then
          if args.size > 1 && (firstAtomOrIdent args[1]!).isSome then
            throw <| IO.userError s!"CST_DISALLOWED_DECIDE_CONFIG {{fname}}"
        if ks == "Lean.Parser.Term.attrInstance" then
          if args.size < 2 then
            throw <| IO.userError s!"CST_MALFORMED_ATTR {{fname}}"
          if (firstAtomOrIdent args[0]!).isSome then
            throw <| IO.userError s!"CST_DISALLOWED_ATTR_KIND {{fname}}"
          let attrBody := args[1]!
          match firstAtomOrIdent attrBody with
          | none => throw <| IO.userError s!"CST_EMPTY_ATTR {{fname}}"
          | some tok =>
            let clean := if tok == "-" then
              if attrBody.getNumArgs > 1 then (firstAtomOrIdent attrBody[1]!).getD "" else ""
            else tok
            if !allowedAttrs.contains clean then
              throw <| IO.userError s!"CST_DISALLOWED_ATTR {{fname}} {{clean}} ({{attrBody.getKind}})"
        if ks == "Lean.Parser.Command.eraseAttr" then
          if args.size < 2 then
            throw <| IO.userError s!"CST_MALFORMED_ERASE_ATTR {{fname}}"
          let clean := (firstAtomOrIdent args[1]!).getD ""
          if !allowedAttrs.contains clean then
            throw <| IO.userError s!"CST_DISALLOWED_ERASE_ATTR {{fname}} {{clean}}"
        if ks == "Lean.Parser.Command.derivingClass" then
          if args.size < 2 then
            throw <| IO.userError s!"CST_MALFORMED_DERIVING {{fname}}"
          if (firstAtomOrIdent args[0]!).isSome then
            throw <| IO.userError s!"CST_DISALLOWED_DERIVING_MOD {{fname}}"
          let cls := (firstAtomOrIdent args[1]!).getD ""
          if !allowedDeriving.contains cls then
            throw <| IO.userError s!"CST_DISALLOWED_DERIVING {{fname}} {{cls}}"
        for c in args do
          walkCheck fname c
      | _ => pure ()

    let rec popNamed (stack : List (Bool × List String)) (rem : List String) : Except String (List (Bool × List String)) :=
      if rem.isEmpty then
        .ok stack
      else
        match stack with
        | [] => .error "unmatched_end"
        | (isNs, segs) :: rest =>
          if !segs.isEmpty && segs.length <= rem.length && rem.drop (rem.length - segs.length) == segs then
            popNamed rest (rem.take (rem.length - segs.length))
          else if rem.length < segs.length && segs.drop (segs.length - rem.length) == rem then
            .ok ((isNs, segs.take (segs.length - rem.length)) :: rest)
          else
            .error "mismatched_end"

    let popEndScope (fname : String) (stack : List (Bool × List String)) (endName? : Option String) : IO (List (Bool × List String)) :=
      match stack, endName? with
      | [], none => throw <| IO.userError s!"CST_UNMATCHED_END {{fname}}"
      | _ :: rest, none => pure rest
      | _, some nm =>
        match popNamed stack (nm.splitOn ".") with
        | .ok s' => pure s'
        | .error reason => throw <| IO.userError s!"CST_UNMATCHED_END {{fname}} {{nm}} ({{reason}})"

    let activeNsPrefix (stack : List (Bool × List String)) : List String :=
      stack.reverse.foldl (fun acc entry => if entry.1 then acc ++ entry.2 else acc) []

    let mut totalCmds : Nat := 0
    for path in files do
      let input ← IO.FS.readFile path
      let ictx := Parser.mkInputContext input path
      let (hdr, pstate, hmsgs) ← Parser.parseHeader ictx
      if hmsgs.hasErrors then
        throw <| IO.userError s!"CST_HEADER_PARSE_ERROR {{path}}"
      let hraw := hdr.raw
      if hraw.getNumArgs < 3 then
        throw <| IO.userError s!"CST_MALFORMED_HEADER {{path}}"
      if hraw[0]!.getNumArgs > 0 then
        throw <| IO.userError s!"CST_DISALLOWED_MODULE_HEADER {{path}}"
      if hraw[1]!.getNumArgs > 0 then
        throw <| IO.userError s!"CST_DISALLOWED_PRELUDE_HEADER {{path}}"
      for imp in hraw[2]!.getArgs do
        if imp.getNumArgs < 6 then
          throw <| IO.userError s!"CST_MALFORMED_IMPORT {{path}}"
        if imp[0]!.getNumArgs > 0 || imp[1]!.getNumArgs > 0 || imp[3]!.getNumArgs > 0 || imp[5]!.getNumArgs > 0 then
          throw <| IO.userError s!"CST_DISALLOWED_IMPORT_MODIFIER {{path}}"
        let target := imp[4]!.getId.toString
        let ok := target == "Init" || target.startsWith "Init." || pkgMods.contains target
        if !ok then
          throw <| IO.userError s!"CST_DISALLOWED_IMPORT {{path}} {{target}}"

      let mut scopeStack : List (Bool × List String) := []
      let mut s := pstate
      while true do
        let (cmd, s', cmsgs) := Parser.parseCommand ictx pmctx s {{}}
        if cmsgs.hasErrors then
          throw <| IO.userError s!"CST_PARSE_ERROR {{path}}"
        let ck := cmd.getKind.toString
        if ck == "Lean.Parser.Command.eoi" then
          break
        if !allowedTop.contains ck then
          throw <| IO.userError s!"CST_DISALLOWED_COMMAND {{path}} {{ck}}"
        if ck == "Lean.Parser.Command.namespace" then
          if cmd.getNumArgs >= 2 then
            let nsStr := cmd[1]!.getId.toString
            scopeStack := (true, nsStr.splitOn ".") :: scopeStack
        if ck == "Lean.Parser.Command.section" then
          if hasAtom "meta" cmd[0]! then
            throw <| IO.userError s!"CST_BANNED_SYNTAX {{path}} meta_section"
          let secName := if cmd.getNumArgs >= 3 then (firstAtomOrIdent cmd[2]!).map (fun x => x.splitOn ".") |>.getD [] else []
          scopeStack := (false, secName) :: scopeStack
        if ck == "Lean.Parser.Command.end" then
          let endNm := if cmd.getNumArgs >= 2 then firstAtomOrIdent cmd[1]! else none
          scopeStack ← popEndScope path scopeStack endNm
        if ck == "Lean.Parser.Command.declaration" then
          if cmd.getNumArgs < 2 then
            throw <| IO.userError s!"CST_MALFORMED_DECL {{path}}"
          let mods := cmd[0]!
          let decl := cmd[1]!
          let dk := decl.getKind.toString
          if !allowedDecl.contains dk then
            throw <| IO.userError s!"CST_DISALLOWED_DECL_KIND {{path}} {{dk}}"
          if mods.getNumArgs >= 7 then
            if mods[4]!.getNumArgs > 0 then
              let mk4 := mods[4]![0]!.getKind.toString
              if mk4 == "Lean.Parser.Command.meta" then
                throw <| IO.userError s!"CST_DISALLOWED_MODIFIER {{path}} meta"
            if mods[5]!.getNumArgs > 0 then
              throw <| IO.userError s!"CST_DISALLOWED_MODIFIER {{path}} unsafe"
            if mods[6]!.getNumArgs > 0 then
              let mk6 := mods[6]![0]!.getKind.toString
              if mk6 == "Lean.Parser.Command.partial" then
                throw <| IO.userError s!"CST_DISALLOWED_MODIFIER {{path}} partial"
          let declRawNm : String :=
            if dk == "Lean.Parser.Command.example" then
              ""
            else if dk == "Lean.Parser.Command.instance" then
              if decl.getNumArgs >= 4 && decl[3]!.getNumArgs >= 1 && decl[3]![0]!.getNumArgs >= 1 then
                decl[3]![0]![0]!.getId.toString
              else ""
            else if decl.getNumArgs >= 2 && decl[1]!.getNumArgs >= 1 then
              decl[1]![0]!.getId.toString
            else
              ""
          let fullDeclNm : String :=
            if declRawNm.isEmpty then ""
            else if declRawNm.startsWith "_root_." then
              (declRawNm.drop 7).toString
            else
              let pfx := activeNsPrefix scopeStack
              if pfx.isEmpty then declRawNm else String.intercalate "." (pfx ++ [declRawNm])
          if fullDeclNm == "ctorIdx._impl" || fullDeclNm.endsWith ".ctorIdx._impl" || declRawNm == "ctorIdx._impl" || declRawNm.endsWith ".ctorIdx._impl" then
            throw <| IO.userError s!"CST_BANNED_SYNTAX {{path}} reserved_ctorIdx_impl:{{fullDeclNm}}"
          if (dk == "Lean.Parser.Command.structure" || dk == "Lean.Parser.Command.inductive") && (fullDeclNm == "ctorIdx" || fullDeclNm.endsWith ".ctorIdx") then
            throw <| IO.userError s!"CST_BANNED_SYNTAX {{path}} reserved_ctorIdx_type:{{fullDeclNm}}"
          if dk == "Lean.Parser.Command.theorem" && !(mods.getNumArgs >= 3 && hasAtom "private" mods[2]!) then
            if !fullDeclNm.isEmpty then
              IO.println s!"AUTHORED_THM {{path}} {{fullDeclNm}}"
        walkCheck path cmd
        totalCmds := totalCmds + 1
        s := s'
    IO.println s!"CST_GATE_OK files={{files.length}} cmds={{totalCmds}}"
"""


def run_prebuild_cst_gate(
    pkg_dir: Path,
    file_paths: list[Path],
    declared_mods: list[str],
    clean_env: dict[str, str],
    repo_root: Path,
) -> tuple[str | None, dict[str, set[str]]]:
    """
    Execute the pure pre-build Lean 4.36.0 CST allowlist gate via isolated `lean --stdin`,
    returning `(err, {rel_lean_path: set_of_cst_authored_public_theorem_names})`.
    """
    script = build_prebuild_cst_gate_script(file_paths, declared_mods)
    proc, tool_err = _run_lean_tool(
        ["lean", "--stdin"],
        cwd=pkg_dir,
        env=clean_env,
        timeout=300,
        input_text=script,
    )
    if tool_err or proc is None:
        return tool_err or "Failed to execute `lean --stdin` for pre-build CST gate", {}
    if proc.returncode != 0:
        detail = (proc.stderr.strip() or proc.stdout.strip() or f"rc={proc.returncode}")
        return f"Pre-build Lean CST gate rejected {pkg_dir.name}:\n{detail}", {}
    if proc.stderr.strip():
        return f"Unexpected stderr during pre-build Lean CST gate:\n{proc.stderr}", {}

    abs_to_rel = {str(p.resolve()): p.relative_to(repo_root).as_posix() for p in file_paths}
    authored_thms: dict[str, set[str]] = {rel: set() for rel in abs_to_rel.values()}
    ok_seen = False
    for raw_line in proc.stdout.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("AUTHORED_THM "):
            parts = line.rsplit(" ", 1)
            if len(parts) != 2 or not parts[0].startswith("AUTHORED_THM "):
                return f"Malformed AUTHORED_THM line:\n{line}", {}
            fpath = parts[0][len("AUTHORED_THM ") :]
            thm_name = parts[1]
            if fpath not in abs_to_rel:
                return f"Unexpected file path in AUTHORED_THM output:\n{line}", {}
            authored_thms[abs_to_rel[fpath]].add(thm_name)
            continue
        if re.fullmatch(r"CST_GATE_OK files=\d+ cmds=\d+", line) and not ok_seen:
            ok_seen = True
            continue
        return f"Unexpected pre-build Lean CST gate output:\n{line}", {}

    if not ok_seen:
        return f"Missing CST_GATE_OK summary line:\n{proc.stdout}", {}
    return None, authored_thms


def _walk_lean_files(root: Path) -> list[Path]:
    """Case-insensitively discover all *.lean files under root (excluding .lake directories)."""
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = [d for d in sorted(dirnames) if d.lower() != ".lake" and not (Path(dirpath) / d).is_symlink()]
        dp = Path(dirpath)
        for fn in sorted(filenames):
            if fn.lower().endswith(".lean"):
                found.append(dp / fn)
    return found


def check_audits_tree_hygiene(repo_root: Path, audits_dir: Path) -> str | None:
    """Reject symlinks, stray top-level audits/*.lean, non-lowercase .lean/config names, dot-dirs, and tracked build artifacts."""
    if audits_dir.is_symlink():
        return "Forbidden symlink at audits/"
    for dirpath, dirnames, filenames in os.walk(audits_dir, followlinks=False):
        dp = Path(dirpath)
        for dname in list(dirnames):
            full_d = dp / dname
            if full_d.is_symlink():
                return f"Forbidden symlink directory under audits/: {full_d.relative_to(repo_root)}"
            if dname.lower() == ".lake":
                if dname != ".lake":
                    return f"Forbidden non-lowercase .lake directory under audits/: {full_d.relative_to(repo_root)}"
                for sub_root, sub_dirs, sub_files in os.walk(full_d, followlinks=False):
                    sr = Path(sub_root)
                    for sd in sub_dirs:
                        if (sr / sd).is_symlink():
                            return f"Forbidden symlink inside .lake: {(sr / sd).relative_to(repo_root)}"
                    for sf in sub_files:
                        p = sr / sf
                        if p.is_symlink():
                            return f"Forbidden symlink inside .lake: {p.relative_to(repo_root)}"
                        if sf.lower().endswith(".lean"):
                            return f"Forbidden .lean source hidden inside .lake/: {p.relative_to(repo_root)}"
                dirnames.remove(dname)
            elif dname.startswith("."):
                return f"Forbidden dot-directory under audits/: {full_d.relative_to(repo_root)}"
        for fname in filenames:
            full_f = dp / fname
            if full_f.is_symlink():
                return f"Forbidden symlink file under audits/: {full_f.relative_to(repo_root)}"
            fn_lc = fname.lower()
            if fn_lc == "lakefile.lean":
                return f"Forbidden lakefile.lean under audits/ (use declarative lakefile.toml): {full_f.relative_to(repo_root)}"
            if fn_lc.endswith(".lean") and not fname.endswith(".lean"):
                return f"Forbidden non-lowercase .lean extension under audits/ (must end with lowercase .lean): {full_f.relative_to(repo_root)}"
            if fn_lc in {"lakefile.toml", "lean-toolchain", "lake-manifest.json"} and fname != fn_lc:
                return f"Forbidden non-lowercase Lean config filename under audits/: {full_f.relative_to(repo_root)}"
            if dp == audits_dir and fn_lc.endswith(".lean"):
                return f"Stray top-level Lean file forbidden (must live inside a package dir): {full_f.relative_to(repo_root)}"

    if (repo_root / ".git").exists():
        clean_git_env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        tracked = subprocess.run(
            ["git", "ls-files", "-z", "--", "audits/"],
            cwd=repo_root,
            env=clean_git_env,
            capture_output=True,
        )
        if tracked.returncode != 0:
            err = tracked.stderr.decode("utf-8", errors="replace").strip()
            return f"git ls-files -z check under audits/ failed: {err}"
        raw_tracked = tracked.stdout.decode("utf-8", errors="surrogateescape")
        for rel in (entry for entry in raw_tracked.split("\0") if entry):
            parts_lc = [seg.lower() for seg in rel.split("/") if seg]
            rel_lc = rel.lower()
            if ".lake" in parts_lc or "__pycache__" in parts_lc or rel_lc.endswith(TRACKED_BUILD_SUFFIXES):
                return f"Forbidden tracked Lean/Python build artifact in git: {rel}"
    return None


def _reject_json_constant(token: str) -> None:
    raise ValueError(f"Non-standard JSON constant forbidden: {token!r}")


def _no_duplicate_json_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out: dict[str, object] = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"Duplicate JSON object key forbidden: {k!r}")
        out[k] = v
    return out


def _loads_strict_json(raw: str) -> object:
    return json.loads(
        raw,
        parse_constant=_reject_json_constant,
        object_pairs_hook=_no_duplicate_json_keys,
    )


def validate_lakefile_and_toolchain(pkg_dir: Path) -> tuple[list[str], str | None]:
    """Validate pinned lean-toolchain, lake-manifest.json (if present), and strict lakefile.toml allowlist."""
    if any(p.name.lower() == "lakefile.lean" for p in pkg_dir.iterdir()):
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
            mf = _loads_strict_json(manifest_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, ValueError) as exc:
            return [], f"{pkg_dir.name}/lake-manifest.json invalid JSON: {exc}"
        if not isinstance(mf, dict):
            return [], f"{pkg_dir.name}/lake-manifest.json must be a JSON object."
        extra_mf = set(mf.keys()) - ALLOWED_MANIFEST_KEYS
        if extra_mf:
            return [], f"{pkg_dir.name}/lake-manifest.json contains disallowed key(s): {sorted(extra_mf)}"
        if mf.get("packages") != [] or mf.get("lakeDir") != ".lake":
            return [], (
                f"{pkg_dir.name}/lake-manifest.json must have packages=[] and lakeDir='.lake', "
                f"got packages={mf.get('packages')!r}, lakeDir={mf.get('lakeDir')!r}."
            )
        if "packagesDir" in mf and mf["packagesDir"] != ".lake/packages":
            return [], (
                f"{pkg_dir.name}/lake-manifest.json packagesDir must be '.lake/packages', "
                f"got {mf['packagesDir']!r}."
            )
        if "fixedToolchain" in mf and not isinstance(mf["fixedToolchain"], bool):
            return [], f"{pkg_dir.name}/lake-manifest.json fixedToolchain must be a boolean."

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
        if name in lib_names:
            return [], f"{pkg_dir.name}/lakefile.toml declares duplicate [[lean_lib]] name: {name!r}"
        lib_names.append(name)

    default_targets = cfg.get("defaultTargets")
    if (
        not isinstance(default_targets, list)
        or not all(isinstance(t, str) for t in default_targets)
        or len(set(default_targets)) != len(default_targets)
        or set(default_targets) != set(lib_names)
    ):
        return [], (
            f"{pkg_dir.name}/lakefile.toml defaultTargets must be a duplicate-free list matching declared lean_lib names {lib_names}, "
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
      - Enforces a strict allowlist on `modData.entries` environment extensions.
      - Emits every compiled `.thmInfo` theorem name (`THM <modName> <constName>`) so Layer 1
        witnesses are verified directly against kernel-checked `.olean` theorem entries.
    """
    import_entries = ", ".join(f"{{ module := `{m} }}" for m in mod_names)
    mod_list = ", ".join(f"`{m}" for m in mod_names)
    allowed_exts_lean = ", ".join(_lean_str(e) for e in ALLOWED_ENV_EXTENSIONS)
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

  -- 2. Inspect EVERY package module header, environment extensions, and EVERY constant
  let allowed : List Name := [`propext, `Classical.choice, `Quot.sound]
  let allowedExts : List String := [{allowed_exts_lean}]
  let mut totalConsts : Nat := 0
  let mut totalThms : Nat := 0
  for modName in mods do
    let some idx := env.getModuleIdx? modName
      | throw <| IO.userError s!"MODULE_NOT_FOUND {{modName}}"
    let modData := env.header.moduleData[idx.toNat]!
    if modData.isModule then
      throw <| IO.userError s!"DISALLOWED_MODULE_SYSTEM {{modName}}"
    let rec stripLams : Expr → Expr
      | .lam _ _ b _ => stripLams b
      | e => e
    let isBenignCtorIdxImpl (c : Name) : Bool :=
      match c with
      | .str (.str indName "ctorIdx") "_impl" =>
        if !modData.constNames.contains indName then false
        else
          match env.find? indName, env.find? (.str indName "ctorIdx"), env.find? c with
          | some (.inductInfo indInfo), some (.defnInfo ctorIdxDef), some (.defnInfo di) =>
            indInfo.ctors.length != 1 &&
            di.safety == .unsafe &&
            di.levelParams == ctorIdxDef.levelParams &&
            di.type == ctorIdxDef.type &&
            match stripLams di.value with
            | .app (.app (.const `getObjTagNat _) _) (.bvar 0) => true
            | _ => false
          | _, _, _ => false
      | _ => false
    let mut ctorIdxImplCount : Nat := 0
    for c in modData.constNames do
      if isBenignCtorIdxImpl c then
        ctorIdxImplCount := ctorIdxImplCount + 1
    let mut implementedByCount : Nat := 0
    for (extName, extEntries) in modData.entries do
      let extStr := extName.toString
      if extStr == "Lean.Compiler.implementedByAttr" then
        implementedByCount := implementedByCount + extEntries.size
      else if !allowedExts.contains extStr then
        throw <| IO.userError s!"DISALLOWED_ENV_EXTENSION {{modName}} uses {{extStr}}"
    if implementedByCount != ctorIdxImplCount then
      throw <| IO.userError s!"DISALLOWED_ENV_EXTENSION {{modName}} Lean.Compiler.implementedByAttr count mismatch (entries={{implementedByCount}} != ctorIdx._impl={{ctorIdxImplCount}})"
    for c in modData.constNames do
      match env.find? c with
      | none => throw <| IO.userError s!"MISSING_CONSTANT {{c}}"
      | some ci =>
        if ci.isUnsafe && !isBenignCtorIdxImpl c then
          throw <| IO.userError s!"DISALLOWED_UNSAFE {{c}}"
        match ci with
        | .axiomInfo _ => throw <| IO.userError s!"DISALLOWED_AXIOM_DECL {{c}}"
        | .opaqueInfo _ => throw <| IO.userError s!"DISALLOWED_OPAQUE_DECL {{c}}"
        | .thmInfo _ =>
          totalThms := totalThms + 1
          let cStr := c.toString
          let isAux := (cStr.splitOn "._proof_").length > 1
          if !Lean.isPrivateName c && !isAux then
            IO.println s!"THM {{modName}} {{cStr}}"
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


def check_package(pkg_dir: Path, repo_root: Path) -> tuple[int, dict[str, set[str]]]:
    """Verify one Lean package and return (rc, {rel_lean_path: set_of_compiled_thmInfo_names})."""
    print(f"Checking Lean package: {pkg_dir.name}")

    lib_names, err = validate_lakefile_and_toolchain(pkg_dir)
    if err:
        print(f"  ERROR: {err}", file=sys.stderr)
        return 1, {}

    lean_files = _walk_lean_files(pkg_dir)
    if not lean_files:
        print(f"  ERROR: No .lean files found in {pkg_dir.name}", file=sys.stderr)
        return 1, {}
    for lf in lean_files:
        if not lf.name.endswith(".lean"):
            print(
                f"  ERROR: Non-lowercase .lean extension forbidden in {pkg_dir.name}: {lf.relative_to(pkg_dir)}",
                file=sys.stderr,
            )
            return 1, {}

    file_mods: list[tuple[Path, str]] = []
    mod_to_rel: dict[str, str] = {}
    for lf in lean_files:
        rel = lf.relative_to(pkg_dir).with_suffix("")
        if not rel.parts or rel.parts[0] not in lib_names:
            print(
                f"  ERROR: Lean source {lf.relative_to(pkg_dir)} is outside declared lean_lib roots {lib_names}.",
                file=sys.stderr,
            )
            return 1, {}
        if rel.parts[0].lower() in RESERVED_STDLIB_ROOTS:
            print(f"  ERROR: Module root {rel.parts[0]!r} shadows reserved stdlib root.", file=sys.stderr)
            return 1, {}
        mod_name = ".".join(rel.parts)
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z][A-Za-z0-9_]*)*", mod_name):
            print(f"  ERROR: Invalid Lean module name: {mod_name!r}", file=sys.stderr)
            return 1, {}
        file_mods.append((lf, mod_name))
        mod_to_rel[mod_name] = lf.relative_to(repo_root).as_posix()

    all_imports = [m for _, m in file_mods]
    declared_mods = set(all_imports)
    missing_libs = [ln for ln in lib_names if ln not in declared_mods]
    if missing_libs:
        print(
            f"  ERROR: Declared lean_lib target(s) in {pkg_dir.name}/lakefile.toml have no discovered root .lean file: {missing_libs}",
            file=sys.stderr,
        )
        return 1, {}

    # Layer A: Fail-closed Python static scan
    for lf, _ in file_mods:
        raw = lf.read_text(encoding="utf-8")
        try:
            stripped = strip_lean_comments(raw)
        except ValueError as exc:
            print(f"  ERROR: {lf.name}: {exc}", file=sys.stderr)
            return 1, {}

        imp_err = check_imports_allowlist(stripped, declared_mods, lf.name)
        if imp_err:
            print(f"  ERROR: {imp_err}", file=sys.stderr)
            return 1, {}

        attr_err = check_attributes_allowlist(stripped, lf.name)
        if attr_err:
            print(f"  ERROR: {attr_err}", file=sys.stderr)
            return 1, {}

        for pattern, label in BANNED_PATTERNS:
            for m in re.finditer(pattern, stripped, flags=re.MULTILINE):
                line_no = stripped[: m.start()].count("\n") + 1
                print(f"  ERROR: Banned construct `{label}` in {lf.name}:{line_no}", file=sys.stderr)
                return 1, {}

    # Strip ALL ELAN/ELAN_*, LEAN/LEAN_*, and LAKE/LAKE_* env vars (including ELAN_HOME /
    # ELAN_TOOLCHAIN) and explicitly disable Lake 5.0's out-of-tree artifact cache and
    # ~/.lake/config.toml so attacker-redirected toolchains or cached .olean files can NEVER
    # bypass typechecking.
    clean_env = {
        k: v
        for k, v in os.environ.items()
        if k not in {"ELAN", "LEAN", "LAKE"}
        and not k.startswith("ELAN_")
        and not k.startswith("LEAN_")
        and not k.startswith("LAKE_")
    }
    clean_env["LAKE_CONFIG"] = os.devnull
    clean_env["LAKE_CACHE_DIR"] = ""
    clean_env["LAKE_ARTIFACT_CACHE"] = "false"
    clean_env["LAKE_RESTORE_ARTIFACTS"] = "false"
    clean_env["LAKE_NO_CACHE"] = "1"

    # Verify the resolved `lean` binary on PATH actually reports the exact pinned toolchain version
    ver_proc, tool_err = _run_lean_tool(["lean", "--version"], cwd=pkg_dir, env=clean_env, timeout=30)
    if tool_err or ver_proc is None:
        print(f"  ERROR: {tool_err}", file=sys.stderr)
        return 1, {}
    if ver_proc.returncode != 0 or not re.search(
        rf"\bversion\s+{re.escape(PINNED_LEAN_VERSION)}(?:,|\s|$)", ver_proc.stdout
    ):
        print(
            f"  ERROR: Resolved `lean --version` does not match pinned {PINNED_TOOLCHAIN} "
            f"(expected version {PINNED_LEAN_VERSION}, got stdout={ver_proc.stdout.strip()!r}, stderr={ver_proc.stderr.strip()!r})",
            file=sys.stderr,
        )
        return 1, {}

    # Layer B: Pre-build native Lean 4.36.0 CST allowlist gate (zero elaboration, zero lexer desync)
    cst_err, authored_thms = run_prebuild_cst_gate(pkg_dir, [lf for lf, _ in file_mods], all_imports, clean_env, repo_root)
    if cst_err:
        print(f"  ERROR: {cst_err}", file=sys.stderr)
        return 1, {}

    # 1. Clean .lake/ before building so forged/stale .olean caches can NEVER bypass typechecking
    lake_dir = pkg_dir / ".lake"
    if lake_dir.exists():
        shutil.rmtree(lake_dir)

    build, tool_err = _run_lean_tool(["lake", "build", "--no-cache"], cwd=pkg_dir, env=clean_env, timeout=600)
    if tool_err or build is None:
        print(f"  ERROR: {tool_err}", file=sys.stderr)
        return 1, {}
    if build.returncode != 0:
        print(build.stdout)
        print(build.stderr, file=sys.stderr)
        return build.returncode, {}
    # Reject any warnings emitted during `lake build` even if exit status was 0
    combined_build_out = f"{build.stdout}\n{build.stderr}"
    for line in combined_build_out.splitlines():
        if re.search(r"\bwarning(?:\([^)]*\))?:", line, flags=re.IGNORECASE):
            print(f"  ERROR: Unexpected Lean warning during lake build:\n{line}", file=sys.stderr)
            return 1, {}

    # 2. Strict post-build .olean* whitelist check
    olean_err = verify_post_build_oleans(pkg_dir, declared_mods)
    if olean_err:
        print(f"  ERROR: {olean_err}", file=sys.stderr)
        return 1, {}

    sysroot_proc, tool_err = _run_lean_tool(["lean", "--print-prefix"], cwd=pkg_dir, env=clean_env, timeout=30)
    if tool_err or sysroot_proc is None:
        print(f"  ERROR: {tool_err}", file=sys.stderr)
        return 1, {}
    if sysroot_proc.returncode != 0 or not sysroot_proc.stdout.strip():
        print(f"  ERROR: Could not resolve Lean sysroot: {sysroot_proc.stderr}", file=sys.stderr)
        return 1, {}
    sysroot = Path(sysroot_proc.stdout.strip())
    pkg_olean_dir = (pkg_dir / ".lake" / "build" / "lib" / "lean").resolve()

    # 3. Isolated kernel/environment inspection (`lean --stdin`, NO `lake env`, sysroot FIRST, ext allowlist)
    audit_script = build_isolated_kernel_audit_script(all_imports, pkg_olean_dir)
    ax_proc, tool_err = _run_lean_tool(
        ["lean", "--stdin"], cwd=pkg_dir, env=clean_env, timeout=300, input_text=audit_script
    )
    if tool_err or ax_proc is None:
        print(f"  ERROR: {tool_err}", file=sys.stderr)
        return 1, {}
    if ax_proc.returncode != 0:
        print(ax_proc.stdout)
        print(ax_proc.stderr, file=sys.stderr)
        return ax_proc.returncode, {}
    if ax_proc.stderr.strip():
        print(f"  ERROR: Unexpected stderr during isolated kernel audit:\n{ax_proc.stderr}", file=sys.stderr)
        return 1, {}

    compiled_thms: dict[str, set[str]] = {rel: set() for rel in mod_to_rel.values()}
    summary_match = None
    for line in ax_proc.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        tm = re.fullmatch(r"THM (\S+) (\S+)", line)
        if tm:
            mname, cname = tm.group(1), tm.group(2)
            if mname not in mod_to_rel:
                print(f"  ERROR: Unexpected module in kernel theorem output: {mname}", file=sys.stderr)
                return 1, {}
            compiled_thms[mod_to_rel[mname]].add(cname)
            continue
        sm = re.fullmatch(r"ISOLATED_AXIOM_AUDIT_OK consts=(\d+) thms=(\d+)", line)
        if sm and summary_match is None:
            summary_match = sm
            continue
        print(f"  ERROR: Unexpected isolated kernel audit output line:\n{line}", file=sys.stderr)
        return 1, {}

    if summary_match is None:
        print(f"  ERROR: Missing ISOLATED_AXIOM_AUDIT_OK summary line:\n{ax_proc.stdout}", file=sys.stderr)
        return 1, {}

    # 4. Official bundled kernel proof-term replay via `leanchecker` (sysroot FIRST in LEAN_PATH)
    leanchecker = sysroot / "bin" / "leanchecker"
    if not leanchecker.is_file():
        print(f"  ERROR: Bundled leanchecker binary missing at {leanchecker}", file=sys.stderr)
        return 1, {}
    checker_env = dict(clean_env)
    checker_env["LEAN_PATH"] = f"{sysroot / 'lib' / 'lean'}{os.pathsep}{pkg_olean_dir}"
    for mod_name in all_imports:
        chk, tool_err = _run_lean_tool(
            [str(leanchecker), mod_name],
            cwd=pkg_dir,
            env=checker_env,
            timeout=300,
            stdin_devnull=True,
        )
        if tool_err or chk is None:
            print(f"  ERROR: {tool_err}", file=sys.stderr)
            return 1, {}
        if chk.returncode != 0 or chk.stderr.strip():
            print(f"  ERROR: leanchecker failed on module {mod_name}:", file=sys.stderr)
            if chk.stdout:
                print(chk.stdout, file=sys.stderr)
            if chk.stderr:
                print(chk.stderr, file=sys.stderr)
            return chk.returncode or 1, {}

    # Intersect compiled public .thmInfo constants with CST-authored public `theorem` declarations
    # so compiler-generated equation/simp/sizeOf theorems are NEVER eligible as Layer 1 witnesses.
    authored_compiled_thms: dict[str, set[str]] = {}
    total_authored_public = 0
    for rel, athms in authored_thms.items():
        cthms = compiled_thms.get(rel, set())
        missing_in_olean = sorted(athms - cthms)
        if missing_in_olean:
            print(
                f"  ERROR: CST-authored public theorem(s) in {rel} missing from compiled .olean .thmInfo: {missing_in_olean}",
                file=sys.stderr,
            )
            return 1, {}
        authored_compiled_thms[rel] = athms & cthms
        total_authored_public += len(authored_compiled_thms[rel])
    if total_authored_public == 0:
        print(f"  ERROR: Lean package {pkg_dir.name} declares zero authored public theorems.", file=sys.stderr)
        return 1, {}

    total_consts, total_thms = int(summary_match.group(1)), int(summary_match.group(2))
    print(
        f"  [PASS] {pkg_dir.name}: {total_authored_public} authored public theorems ({total_thms} compiled .thmInfo, "
        f"{total_consts} total constants) pre-build CST + isolated-kernel + ext-allowlist + leanchecker replayed "
        f"(loadExts=false, Init-only), 0 warnings, standard axioms only {sorted(ALLOWED_AXIOMS)}."
    )
    return 0, authored_compiled_thms


def _discover_regular_claims_files(repo_root: Path) -> tuple[list[Path], list[str]]:
    """Return all regular in-repo campaigns/*/claims.json files, rejecting symlinks and empty campaigns/."""
    repo_real = repo_root.resolve()
    campaigns_dir = repo_real / "campaigns"
    if campaigns_dir.is_symlink() or not campaigns_dir.is_dir():
        return [], ["Missing or symlinked campaigns/ directory"]
    files: list[Path] = []
    errors: list[str] = []
    for entry in sorted(campaigns_dir.iterdir()):
        if entry.is_symlink():
            errors.append(f"Forbidden symlink in campaigns/: {entry.name}")
            continue
        if not entry.is_dir():
            continue
        cp = entry / "claims.json"
        if cp.is_symlink():
            errors.append(f"Forbidden symlink in campaign path: campaigns/{entry.name}/claims.json")
            continue
        if cp.exists():
            cp_real = cp.resolve()
            if not cp_real.is_file() or not cp_real.is_relative_to(repo_real):
                errors.append(f"Invalid campaign claims file: campaigns/{entry.name}/claims.json")
                continue
            files.append(cp_real)
    if not files and not errors:
        errors.append("No campaign claims.json files found under campaigns/")
    return files, errors


def verify_lean_witnesses_against_oleans(
    repo_root: Path, compiled_thms: dict[str, set[str]]
) -> tuple[list[str], list[tuple[str, str, str]]]:
    """
    Verify every `kind == 'lean'` Layer 1 witness resolves to EXACTLY ONE compiled public
    non-auxiliary `.thmInfo` constant in its module.
    """
    claims_files, disc_errors = _discover_regular_claims_files(repo_root)
    if disc_errors:
        return disc_errors, []
    errors: list[str] = []
    resolved: list[tuple[str, str, str]] = []
    for claims_path in claims_files:
        try:
            data = _loads_strict_json(claims_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, ValueError) as exc:
            errors.append(f"Invalid JSON in {claims_path.relative_to(repo_root.resolve()).as_posix()}: {exc}")
            continue
        if not isinstance(data, dict):
            errors.append(f"Expected JSON object in {claims_path.relative_to(repo_root.resolve()).as_posix()}")
            continue
        for claim in data.get("claims", []):
            cid = claim.get("id", "?")
            for idx, w in enumerate(claim.get("layer1_witnesses", [])):
                if not isinstance(w, dict) or w.get("kind") != "lean":
                    continue
                rel = w.get("file", "")
                sym = w.get("symbol", "")
                if rel not in compiled_thms:
                    errors.append(
                        f"Claim {cid} layer1_witnesses[{idx}]: Lean witness file {rel!r} was not verified as a compiled package module"
                    )
                    continue
                thms = compiled_thms[rel]
                # Collect ALL exact AND suffix matches before checking uniqueness so a `_root_`
                # theorem cannot silently capture an unqualified witness name over a namespaced one.
                matches = sorted(c for c in thms if c == sym or c.endswith("." + sym))
                if len(matches) == 0:
                    errors.append(
                        f"Claim {cid} layer1_witnesses[{idx}]: `{sym}` is NOT a compiled public .thmInfo theorem in {rel}"
                    )
                elif len(matches) > 1:
                    errors.append(
                        f"Claim {cid} layer1_witnesses[{idx}]: `{sym}` is ambiguous in {rel} "
                        f"(matches {matches}); specify the unique fully qualified theorem name"
                    )
                else:
                    resolved.append((cid, rel, matches[0]))
    if not resolved and not errors:
        errors.append("Zero Lean Layer 1 witnesses discovered across campaigns/*/claims.json")
    return errors, resolved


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
            any(p.name.lower() in {"lakefile.toml", "lakefile.lean"} for p in d.iterdir())
            or bool(_walk_lean_files(d))
        )
    )
    if not pkg_dirs:
        print("No Lean packages found under audits/.", file=sys.stderr)
        return 1

    all_compiled_thms: dict[str, set[str]] = {}
    for pkg in pkg_dirs:
        rc, pkg_thms = check_package(pkg, repo_root)
        if rc != 0:
            return rc
        all_compiled_thms.update(pkg_thms)

    witness_errs, resolved_witnesses = verify_lean_witnesses_against_oleans(repo_root, all_compiled_thms)
    if witness_errs:
        for err in witness_errs:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(
        f"  [PASS] Verified all {len(resolved_witnesses)} Layer 1 Lean witnesses uniquely against authored public compiled .olean .thmInfo constants:"
    )
    for cid, rel, full_name in resolved_witnesses:
        print(f"    - {cid}: {full_name} ({rel})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
