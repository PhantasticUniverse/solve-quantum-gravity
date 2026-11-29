#!/usr/bin/env python3
"""
Strict isolated Python pytest runner + Layer 1 witness execution gate for solvequantumgravity.com.

Security & integrity invariants:
  1. Discovers every Python audit suite under `audits/*/` (requiring at least one `test_*.py`
     for every suite containing any `.py` file) and FORBIDS `conftest.py`, `pytest.ini`,
     `tox.ini`, `setup.cfg`, `pyproject.toml`, symlinks, bytecode/compiled files, and any `.py`
     module or directory whose stem shadows Python stdlib/builtins or installed frameworks.
  2. Executes EACH suite in a fresh isolated Python subprocess (`-B -s`) with `--noconftest`,
     `--import-mode=append`, `-o addopts=`, `-c /dev/null`, `-p no:cacheprovider`,
     `PYTHONDONTWRITEBYTECODE=1`, `PYTHONNOUSERSITE=1`, and `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`,
     stripping `PYTHONPATH`/`PYTHONSTARTUP`/`PYTEST_ADDOPTS`/`PYTEST_PLUGINS`, scrubbing
     `sys.argv`, pruning repo paths before importing `pytest`, and appending `suite_dir` after
     stdlib & site-packages so suite helpers cannot shadow installed frameworks or collide.
  3. Streams real-time append-only failure/skip/xfail/plugin events AND the final summary over an
     anonymous inherited pipe (`os.pipe()` + `pass_fds`) authenticated with a per-run HMAC-SHA256
     nonce delivered over a separate one-shot pipe drained and closed BEFORE importing `pytest`
     (never passed via process `envp` or `argv`), while disabling pytest's debugger plugin
     (`-p no:debugging`) and AST-gating all `audits/**/*.py` files against `pytest_plugins` /
     `pytest_*` hook definitions and forbidden introspection fixtures (`request`, `pytestconfig`,
     `monkeypatch`).
  4. Hooks `pytest_collectreport`, `pytest_deselected`, `pytest_collection_finish`, and
     `pytest_runtest_logreport` to FORBID collection-stage skips/errors (`allow_module_level`,
     `importorskip`), deselections, introspection fixtures (`request`, `pytestconfig`, `monkeypatch`),
     empty `test_*.py` files, runtime skips/xfails/failures, and early `pytest.exit(..., returncode=0)`
     aborts — verifying exact collected-vs-passed parity over full parametrized case IDs.
  5. Verifies that EVERY `"symbolic"` and `"numerical"` Layer 1 witness in
     `campaigns/*/claims.json` actually executed and passed.

Threat-model note (see GOVERNANCE.md §3.4):
  Unlike Lean 4 (which replays proof terms out-of-process in the standalone `leanchecker` kernel),
  CPython executes contributor test code in-process with `pytest` and scientific libraries and
  provides no in-process memory or object-graph sandbox (including frame/traceback introspection
  such as `sys._getframe`/`tb_frame`, `gc`/`ctypes`, raw `type.__getattribute__`/`super`, and
  transient single-test mutation-and-restoration of top-level heap metaclasses). This runner
  therefore enforces structural completeness, ordinary-API fixture/guard isolation, anti-skip/
  anti-hook integrity, environment isolation, and authenticated reporting — NOT an adversarial
  in-process CPython sandbox. Mandatory human PR diff review before CI approval ("Require approval
  for all external contributors") and merge is the adversarial code boundary for untrusted
  external Python contributions.
"""

from __future__ import annotations

import ast
import builtins
import ctypes
import hashlib
import hmac
import inspect
import json
import os
import secrets
import shutil
import site
import subprocess
import sys
import sysconfig
import types
import unittest
from pathlib import Path
from typing import Callable

sys.dont_write_bytecode = True

FORBIDDEN_PYTEST_FILES = {
    "conftest.py",
    "pytest.ini",
    ".pytest.ini",
    "pytest.toml",
    ".pytest.toml",
    "tox.ini",
    "setup.cfg",
    "pyproject.toml",
    "sitecustomize.py",
    "usercustomize.py",
    "pyvenv.cfg",
    "pytest.py",
    "_pytest.py",
    "pluggy.py",
}
FORBIDDEN_PYTEST_DIRS = {"_pytest", "pytest", "pluggy", ".venv", "__pycache__", "sitecustomize", "usercustomize"}
FORBIDDEN_COMPILED_SUFFIXES = (".pyc", ".pyo", ".so", ".pyd", ".dylib", ".dll", ".pth")


FORBIDDEN_PYTEST_FIXTURES = frozenset({"request", "pytestconfig", "monkeypatch"})
_ASSERTION_UTIL_DYNAMIC_ATTRS = frozenset({"_reprcompare", "_config", "_assertion_pass"})
_BENIGN_FRAMEWORK_CLS_ATTRS = frozenset({"_pytest_diamond_inheritance_warning_shown"})
_CAPLOG_PUBLIC_ATTRS = frozenset(
    {"at_level", "clear", "filtering", "get_records", "handler", "messages", "record_tuples", "records", "set_level", "text"}
)
_SUBTESTS_PUBLIC_ATTRS = frozenset({"test"})
_CAPSYS_PUBLIC_ATTRS = frozenset({"disabled", "readouterr"})
_RECWARN_PUBLIC_ATTRS = frozenset({"clear", "list", "pop"})
_TMPFACTORY_PUBLIC_ATTRS = frozenset({"getbasetemp", "mktemp"})
_FORBIDDEN_FIXTURE_ATTRS = frozenset({"request", "config", "session", "node", "item", "ihook", "pluginmanager", "from_config"})


_BLOCKED_CLASS_META_ATTRS = frozenset(
    {
        "__dict__",
        "__getattribute__",
        "__getattr__",
        "__setattr__",
        "__delattr__",
        "__init__",
        "__new__",
        "__del__",
        "__call__",
        "__enter__",
        "__exit__",
        "__len__",
        "__iter__",
        "__getitem__",
        "__repr__",
        "__dir__",
        "__base__",
        "__bases__",
        "__mro__",
        "__subclasses__",
        "mro",
    }
)


def _build_safe_fixture_proxies():
    """
    Build zero-slot, closure-private, __getattribute__-mediated read-only proxies for built-in
    pytest fixtures (`caplog`, `capsys`, `subtests`, `recwarn`, `tmp_path_factory`, etc.).
    Storing backing objects in closure-private tables keyed by object id (with __slots__ = ()
    and __getattribute__ instead of __getattr__), sealed unconditionally from birth via a
    zero-closure `_SealedMeta` metaclass and proxying `contextlib.ExitStack` `__enter__`/`__exit__`
    lookups through `_SafeMethodProxy`, prevents ordinary attribute, metaclass, and ExitStack
    access from exposing the live underlying pytest fixture objects.
    """
    self_file = Path(__file__).resolve()
    stdlib_dir = sysconfig.get_paths().get("stdlib")
    stdlib_contextlib = (Path(stdlib_dir).resolve() / "contextlib.py") if stdlib_dir else None

    cm_store: dict[int, object] = {}
    fn_store: dict[int, Callable] = {}
    fx_store: dict[int, tuple[object, frozenset[str] | None]] = {}
    blocked_cls_attrs = _BLOCKED_CLASS_META_ATTRS

    def _caller_path(frame) -> Path | None:
        if frame is None:
            return None
        raw_fn = getattr(frame.f_code, "co_filename", "")
        if not raw_fn or raw_fn.startswith("<"):
            return None
        try:
            return Path(raw_fn).resolve()
        except OSError:
            return None

    # Build _SealedMeta in an isolated namespace with ZERO closures and ZERO references to
    # __main__ or proxy backing stores so type(type(proxy)) blocks every sensitive attribute
    # on _OpaqueProxyMeta unconditionally without any mutable `sealed` flag.
    _sealed_ns = {
        "__name__": __name__,
        "__builtins__": {
            "__build_class__": builtins.__build_class__,
            "AttributeError": AttributeError,
            "type": type,
        },
    }
    exec(
        """
class _SealedMeta(type):
    def __getattribute__(cls, name):
        if name in {
            "__dict__", "__getattribute__", "__getattr__", "__setattr__", "__delattr__",
            "__init__", "__new__", "__del__", "__call__", "__enter__", "__exit__",
            "__len__", "__iter__", "__getitem__", "__repr__", "__dir__",
            "__base__", "__bases__", "__mro__", "__subclasses__", "mro",
        }:
            raise AttributeError(f"Access to internal proxy metaclass attribute `{name}` is forbidden")
        return type.__getattribute__(cls, name)

    def __setattr__(cls, name, value):
        raise AttributeError(f"Mutating proxy metaclass attribute `{name}` is forbidden")

    def __delattr__(cls, name):
        raise AttributeError(f"Deleting proxy metaclass attribute `{name}` is forbidden")
""",
        _sealed_ns,
    )
    _SealedMeta = _sealed_ns.pop("_SealedMeta")
    _sealed_ns.pop("__name__", None)
    _sealed_ns["__builtins__"].pop("__build_class__", None)

    def _opaq_getattribute(cls, name: str):
        if name in blocked_cls_attrs:
            caller_fp = _caller_path(sys._getframe(1))
            if caller_fp == self_file:
                return type.__getattribute__(cls, name)
            if name in {"__enter__", "__exit__"} and stdlib_contextlib is not None and caller_fp == stdlib_contextlib:
                return _SafeMethodProxy(type.__getattribute__(cls, name))
            raise AttributeError(f"Access to internal proxy class attribute `{name}` is forbidden")
        return type.__getattribute__(cls, name)

    def _opaq_setattr(cls, name: str, value: object) -> None:
        raise AttributeError(f"Mutating proxy class attribute `{name}` is forbidden")

    def _opaq_delattr(cls, name: str) -> None:
        raise AttributeError(f"Deleting proxy class attribute `{name}` is forbidden")

    _OpaqueProxyMeta = type.__new__(
        _SealedMeta,
        "_OpaqueProxyMeta",
        (type,),
        {
            "__module__": __name__,
            "__getattribute__": _opaq_getattribute,
            "__setattr__": _opaq_setattr,
            "__delattr__": _opaq_delattr,
        },
    )

    def _cm_new(cls, cm: object):
        if _caller_path(sys._getframe(1)) != self_file:
            raise TypeError("Direct instantiation of internal context-manager proxy is forbidden")
        inst = object.__new__(cls)
        cm_store[id(inst)] = cm
        return inst

    def _cm_del(self) -> None:
        cm_store.pop(id(self), None)

    def _cm_enter(self) -> object:
        cm = cm_store.get(id(self))
        if cm is None:
            raise AttributeError("Detached context-manager proxy")
        res = cm.__enter__()
        if res is cm:
            return self
        return res

    def _cm_exit(self, exc_type, exc_val, exc_tb) -> object:
        cm = cm_store.get(id(self))
        if cm is None:
            raise AttributeError("Detached context-manager proxy")
        return cm.__exit__(exc_type, exc_val, exc_tb)

    def _cm_getattribute(self, name: str) -> object:
        if name == "__class__":
            return object.__getattribute__(self, "__class__")
        raise AttributeError(f"Access to internal context-manager attribute `{name}` is forbidden")

    def _cm_setattr(self, name: str, value: object) -> None:
        raise AttributeError("Mutating context-manager proxy attributes is forbidden")

    def _cm_delattr(self, name: str) -> None:
        raise AttributeError("Deleting context-manager proxy attributes is forbidden")

    def _cm_dir(self) -> list[str]:
        return []

    def _cm_repr(self) -> str:
        return "<SafeContextManagerProxy>"

    _SafeContextManagerProxy = type.__new__(
        _OpaqueProxyMeta,
        "_SafeContextManagerProxy",
        (),
        {
            "__module__": __name__,
            "__doc__": "Read-only zero-slot context-manager proxy hiding generator frames / internal fixture refs.",
            "__slots__": (),
            "__new__": _cm_new,
            "__del__": _cm_del,
            "__enter__": _cm_enter,
            "__exit__": _cm_exit,
            "__getattribute__": _cm_getattribute,
            "__setattr__": _cm_setattr,
            "__delattr__": _cm_delattr,
            "__dir__": _cm_dir,
            "__repr__": _cm_repr,
        },
    )

    def _fn_new(cls, fn: Callable):
        if _caller_path(sys._getframe(1)) != self_file:
            raise TypeError("Direct instantiation of internal fixture method proxy is forbidden")
        inst = object.__new__(cls)
        fn_store[id(inst)] = fn
        return inst

    def _fn_del(self) -> None:
        fn_store.pop(id(self), None)

    def _fn_call(self, *args: object, **kwargs: object) -> object:
        fn = fn_store.get(id(self))
        if fn is None:
            raise AttributeError("Detached fixture method proxy")
        res = fn(*args, **kwargs)
        if (
            hasattr(res, "__enter__")
            and hasattr(res, "__exit__")
            and not isinstance(res, (Path, _SafeFixtureProxy, _SafeContextManagerProxy))
        ):
            return _SafeContextManagerProxy(res)
        return res

    def _fn_getattribute(self, name: str) -> object:
        if name == "__class__":
            return object.__getattribute__(self, "__class__")
        raise AttributeError(f"Access to internal fixture method attribute `{name}` is forbidden")

    def _fn_setattr(self, name: str, value: object) -> None:
        raise AttributeError("Mutating fixture method proxy attributes is forbidden")

    def _fn_delattr(self, name: str) -> None:
        raise AttributeError("Deleting fixture method proxy attributes is forbidden")

    def _fn_dir(self) -> list[str]:
        return []

    def _fn_repr(self) -> str:
        return "<SafeMethodProxy>"

    _SafeMethodProxy = type.__new__(
        _OpaqueProxyMeta,
        "_SafeMethodProxy",
        (),
        {
            "__module__": __name__,
            "__doc__": "Callable zero-slot proxy hiding bound-method __self__/__func__ and function __closure__/__globals__.",
            "__slots__": (),
            "__new__": _fn_new,
            "__del__": _fn_del,
            "__call__": _fn_call,
            "__getattribute__": _fn_getattribute,
            "__setattr__": _fn_setattr,
            "__delattr__": _fn_delattr,
            "__dir__": _fn_dir,
            "__repr__": _fn_repr,
        },
    )

    def _fx_new(cls, inner: object, allowed: frozenset[str] | None):
        if _caller_path(sys._getframe(1)) != self_file:
            raise TypeError("Direct instantiation of internal pytest fixture proxy is forbidden")
        inst = object.__new__(cls)
        fx_store[id(inst)] = (inner, allowed)
        return inst

    def _fx_del(self) -> None:
        fx_store.pop(id(self), None)

    def _fx_getattribute(self, name: str) -> object:
        if name == "__class__":
            return object.__getattribute__(self, "__class__")
        if not isinstance(name, str) or name.startswith("_") or name in _FORBIDDEN_FIXTURE_ATTRS:
            raise AttributeError(f"Access to internal/restricted pytest fixture attribute `{name}` is forbidden")
        entry = fx_store.get(id(self))
        if entry is None:
            raise AttributeError("Detached pytest fixture proxy")
        if entry[1] is not None and name not in entry[1]:
            raise AttributeError(f"Access to internal/restricted pytest fixture attribute `{name}` is forbidden")
        val = getattr(entry[0], name)
        if callable(val):
            return _SafeMethodProxy(val)
        return val

    def _fx_setattr(self, name: str, value: object) -> None:
        raise AttributeError("Mutating built-in pytest fixture attributes is forbidden")

    def _fx_delattr(self, name: str) -> None:
        raise AttributeError("Deleting built-in pytest fixture attributes is forbidden")

    def _fx_dir(self) -> list[str]:
        entry = fx_store.get(id(self))
        if entry is None:
            return []
        _, allowed = entry
        return sorted(allowed) if allowed is not None else []

    def _fx_repr(self) -> str:
        entry = fx_store.get(id(self))
        if entry is None:
            return "<SafeFixtureProxy detached>"
        return f"<SafeFixtureProxy {type(entry[0]).__name__}>"

    _SafeFixtureProxy = type.__new__(
        _OpaqueProxyMeta,
        "_SafeFixtureProxy",
        (),
        {
            "__module__": __name__,
            "__doc__": "Read-only zero-slot public-API proxy preventing built-in pytest fixtures from leaking Item/FixtureRequest/Session/Config.",
            "__slots__": (),
            "__new__": _fx_new,
            "__del__": _fx_del,
            "__getattribute__": _fx_getattribute,
            "__setattr__": _fx_setattr,
            "__delattr__": _fx_delattr,
            "__dir__": _fx_dir,
            "__repr__": _fx_repr,
        },
    )

    def _seq_len(self) -> int:
        entry = fx_store.get(id(self))
        if entry is None:
            raise AttributeError("Detached pytest fixture proxy")
        return len(entry[0])

    def _seq_iter(self):
        entry = fx_store.get(id(self))
        if entry is None:
            raise AttributeError("Detached pytest fixture proxy")
        return iter(entry[0])

    def _seq_getitem(self, idx):
        entry = fx_store.get(id(self))
        if entry is None:
            raise AttributeError("Detached pytest fixture proxy")
        return entry[0][idx]

    _SafeSequenceFixtureProxy = type.__new__(
        _OpaqueProxyMeta,
        "_SafeSequenceFixtureProxy",
        (_SafeFixtureProxy,),
        {
            "__module__": __name__,
            "__doc__": "Sequence-capable read-only zero-slot proxy for `recwarn`.",
            "__slots__": (),
            "__len__": _seq_len,
            "__iter__": _seq_iter,
            "__getitem__": _seq_getitem,
        },
    )

    return _SafeContextManagerProxy, _SafeMethodProxy, _SafeFixtureProxy, _SafeSequenceFixtureProxy


(
    _SafeContextManagerProxy,
    _SafeMethodProxy,
    _SafeFixtureProxy,
    _SafeSequenceFixtureProxy,
) = _build_safe_fixture_proxies()


def _expected_parametrize_cases(marks: list[object]) -> tuple[list[dict[str, object]] | None, frozenset[str], str | None]:
    """
    Compute exact expected Cartesian product of frozen parameter dicts for verified
    `@pytest.mark.parametrize(...)` marks. Returns `(expected_dicts, indirect_names, error_msg)`.
    """
    per_mark_cases: list[list[dict[str, object]]] = []
    indirect_names: set[str] = set()
    for m in marks:
        m_args = getattr(m, "args", ())
        m_kwargs = getattr(m, "kwargs", {})
        indirect_spec = m_args[2] if len(m_args) >= 3 else m_kwargs.get("indirect", False)
        if len(m_args) >= 1:
            argnames = m_args[0]
        elif "argnames" in m_kwargs:
            argnames = m_kwargs["argnames"]
        else:
            return None, frozenset(indirect_names), "missing argnames in @pytest.mark.parametrize"
        if len(m_args) >= 2:
            argvalues = m_args[1]
        elif "argvalues" in m_kwargs:
            argvalues = m_kwargs["argvalues"]
        else:
            return None, frozenset(indirect_names), "missing argvalues in @pytest.mark.parametrize"
        if isinstance(argnames, str):
            names = [n.strip() for n in argnames.split(",") if n.strip()]
            force_tuple = len(names) == 1
        elif isinstance(argnames, (list, tuple)):
            names = [str(n).strip() for n in argnames if str(n).strip()]
            force_tuple = False
        else:
            return None, frozenset(indirect_names), f"unsupported argnames type {type(argnames).__name__}"
        if not names:
            return None, frozenset(indirect_names), "empty argnames in @pytest.mark.parametrize"
        if indirect_spec is True:
            indirect_names.update(names)
        elif isinstance(indirect_spec, (list, tuple)):
            indirect_names.update(str(n).strip() for n in indirect_spec if str(n).strip())
        elif indirect_spec not in (False, None):
            return None, frozenset(indirect_names), f"unsupported indirect specification type {type(indirect_spec).__name__}"
        if not isinstance(argvalues, tuple):
            return None, frozenset(indirect_names), "unfrozen argvalues in @pytest.mark.parametrize"
        if len(argvalues) == 0:
            return None, frozenset(indirect_names), "empty argvalues in @pytest.mark.parametrize"
        cases_for_mark: list[dict[str, object]] = []
        for elem in argvalues:
            if type(elem).__name__ == "ParameterSet" and hasattr(elem, "values"):
                if getattr(elem, "marks", ()):
                    return None, frozenset(indirect_names), "forbidden marks inside pytest.param(...)"
                vals = tuple(elem.values)
            elif force_tuple:
                vals = (elem,)
            else:
                try:
                    vals = tuple(elem)
                except TypeError:
                    return None, frozenset(indirect_names), "non-iterable sequence-argnames parametrize case"
            if len(vals) != len(names):
                return None, frozenset(indirect_names), f"parametrize value count mismatch ({len(vals)} != {len(names)})"
            cases_for_mark.append({nm: _deep_freeze_value(v) for nm, v in zip(names, vals)})
        per_mark_cases.append(cases_for_mark)

    product: list[dict[str, object]] = [{}]
    for cases in per_mark_cases:
        next_prod: list[dict[str, object]] = []
        for acc in product:
            for c in cases:
                merged = dict(acc)
                merged.update(c)
                next_prod.append(merged)
        product = next_prod
    return product, frozenset(indirect_names), None


def _const_key(c: object) -> object:
    if isinstance(c, types.CodeType):
        return ("code", _code_fingerprint(c))
    if isinstance(c, tuple):
        return ("tuple", tuple(_const_key(x) for x in c))
    if isinstance(c, frozenset):
        return ("frozenset", frozenset(_const_key(x) for x in c))
    if isinstance(c, float):
        return ("float", repr(c))
    return (type(c).__qualname__, c)


def _code_fingerprint(co: types.CodeType) -> tuple:
    return (
        co.co_name,
        co.co_qualname,
        co.co_firstlineno,
        co.co_argcount,
        co.co_posonlyargcount,
        co.co_kwonlyargcount,
        co.co_nlocals,
        co.co_flags,
        co.co_code,
        tuple(_const_key(c) for c in co.co_consts),
        co.co_names,
        co.co_varnames,
        co.co_freevars,
        co.co_cellvars,
    )


def _deep_freeze_value(val: object, _seen: set[int] | None = None) -> object:
    if val is None or isinstance(val, (bool, int, str, bytes)):
        return (type(val).__qualname__, val)
    if isinstance(val, float):
        return ("float", repr(val))
    if isinstance(val, complex):
        return ("complex", repr(val.real), repr(val.imag))
    if _seen is None:
        _seen = set()
    oid = id(val)
    if oid in _seen:
        return ("cycle", type(val).__qualname__, oid)
    _seen.add(oid)
    try:
        if isinstance(val, tuple):
            return (type(val).__qualname__, tuple(_deep_freeze_value(x, _seen) for x in val))
        if isinstance(val, list):
            return ("list", tuple(_deep_freeze_value(x, _seen) for x in val))
        if isinstance(val, (set, frozenset)):
            return (type(val).__qualname__, tuple(sorted((_deep_freeze_value(x, _seen) for x in val), key=repr)))
        if isinstance(val, (dict, types.MappingProxyType)):
            return (
                "mapping",
                tuple(sorted(((_deep_freeze_value(k, _seen), _deep_freeze_value(v, _seen)) for k, v in val.items()), key=repr)),
            )
        tolist = getattr(val, "tolist", None)
        if callable(tolist) and hasattr(val, "shape") and hasattr(val, "dtype"):
            try:
                return (type(val).__qualname__, getattr(val, "shape", None), str(getattr(val, "dtype", "")), _deep_freeze_value(tolist(), _seen))
            except Exception:
                pass
        if not isinstance(val, (type, types.ModuleType, types.FunctionType, types.BuiltinFunctionType)):
            attr_entries: list[tuple[str, object]] = []
            has_state = False
            try:
                vdict = object.__getattribute__(val, "__dict__")
                if isinstance(vdict, dict):
                    has_state = True
                    for k, v in vdict.items():
                        attr_entries.append((f"d:{k}", _deep_freeze_value(v, _seen)))
            except AttributeError:
                pass
            seen_slots: set[str] = set()
            for base_cls in type(val).__mro__:
                raw_slots = base_cls.__dict__.get("__slots__")
                if not raw_slots:
                    continue
                slot_iter = (raw_slots,) if isinstance(raw_slots, str) else raw_slots
                for slot_nm in slot_iter:
                    if not isinstance(slot_nm, str) or slot_nm in {"__dict__", "__weakref__"} or slot_nm in seen_slots:
                        continue
                    seen_slots.add(slot_nm)
                    has_state = True
                    try:
                        sval = object.__getattribute__(val, slot_nm)
                        attr_entries.append((f"s:{slot_nm}", _deep_freeze_value(sval, _seen)))
                    except AttributeError:
                        attr_entries.append((f"s:{slot_nm}", ("<unset>",)))
            if has_state:
                attr_entries.sort(key=lambda kv: kv[0])
                return (type(val).__qualname__, oid, tuple(attr_entries))
        return (type(val).__qualname__, oid, repr(val))
    finally:
        _seen.discard(oid)


class StrictWitnessRecorder:
    def __init__(
        self,
        repo_root: Path,
        allowed_plugin_roots: list[Path],
        emit_event: Callable[[dict[str, object]], None] | None = None,
        on_pyfunc_pass: Callable[[str], None] | None = None,
    ) -> None:
        object.__setattr__(self, "_guards_active", False)
        self.repo_root = repo_root.resolve()
        self.allowed_plugin_roots = [r.resolve() for r in allowed_plugin_roots]
        self._emit_event = emit_event
        self._on_pyfunc_pass = on_pyfunc_pass
        self._self_file_resolved = Path(__file__).resolve()
        self.rootpath = self.repo_root
        self.collected_nodeids: list[str] = []
        self.collected_files: dict[str, int] = {}
        self.collected_symbols: set[tuple[str, str]] = set()
        self._module_collectors: list[object] = []
        self.nodeid_to_rel: dict[str, str] = {}
        self.setup_passed: set[str] = set()
        self.call_passed: set[str] = set()
        self.teardown_passed: set[str] = set()
        self.passed_nodeids: list[str] = []
        self.passed_witnesses: set[tuple[str, str]] = set()
        self._verified_test_fns: dict[tuple[str, str], tuple[types.FunctionType, tuple, dict, object, object]] = {}
        self._item_param_snapshots: dict[str, dict[str, object]] = {}
        self._item_indirect_params: dict[str, frozenset[str]] = {}
        self._mark_snapshots: dict[int, object] = {}
        self._guarded_internal_mods: list[tuple[str, types.ModuleType, type, dict[str, int]]] = []
        self._guarded_internal_mod_cls: type | None = None
        self._framework_class_snaps: list[tuple[str, type, dict[str, int], tuple[type, ...]]] = []
        self._hot_framework_class_snaps: list[tuple[str, type, dict[str, int], tuple[type, ...]]] = []
        self._orig_rewrite_asserts = None
        self._session_config = None
        self._session = None
        self._collected_items_snapshot: tuple[object, ...] | None = None
        self._wrapped_user_fdef_ids: set[int] = set()
        self._fn_code_fingerprint = _code_fingerprint
        self._fn_deep_freeze_value = _deep_freeze_value
        self._fn_expected_parametrize_cases = _expected_parametrize_cases
        self._fn_ast_parse = ast.parse
        self._fn_compile = compile
        self._guards_active: bool = False
        self.collect_skipped: list[str] = []
        self.collect_failed: list[str] = []
        self.deselected: list[str] = []
        self.skipped: list[str] = []
        self.xfailed: list[str] = []
        self.failed: list[str] = []
        self.forbidden_plugins: list[str] = []
        self.skipped_plugins: list[str] = []
        self.plugins_frozen: bool = False
        self.initial_plugin_ids: set[int] = set()
        self.session_finished: bool = False
        self.session_exitstatus: int | None = None
        self.session_shouldstop: bool = False

    def _caller_is_internal_or_framework(self, frame) -> bool:
        if frame is None:
            return False
        raw_fn = getattr(frame.f_code, "co_filename", "")
        if not raw_fn or raw_fn.startswith("<"):
            return False
        try:
            fp = Path(raw_fn).resolve()
        except OSError:
            return False
        if fp == object.__getattribute__(self, "_self_file_resolved"):
            return True
        return any(fp.is_relative_to(root) for root in object.__getattribute__(self, "allowed_plugin_roots"))

    def __getattribute__(self, name: str):
        if object.__getattribute__(self, "_guards_active"):
            if not object.__getattribute__(self, "_caller_is_internal_or_framework")(sys._getframe(1)):
                raise AttributeError(f"External access to StrictWitnessRecorder.{name} is forbidden")
        return object.__getattribute__(self, name)

    def __setattr__(self, name: str, value: object) -> None:
        if (
            "_guards_active" in object.__getattribute__(self, "__dict__")
            and object.__getattribute__(self, "_guards_active")
            and not object.__getattribute__(self, "_caller_is_internal_or_framework")(sys._getframe(1))
        ):
            raise AttributeError(f"External mutation of StrictWitnessRecorder.{name} is forbidden")
        return object.__setattr__(self, name, value)

    def __delattr__(self, name: str) -> None:
        if (
            "_guards_active" in object.__getattribute__(self, "__dict__")
            and object.__getattribute__(self, "_guards_active")
            and not object.__getattribute__(self, "_caller_is_internal_or_framework")(sys._getframe(1))
        ):
            raise AttributeError(f"External deletion of StrictWitnessRecorder.{name} is forbidden")
        return object.__delattr__(self, name)

    def _record_violation(self, event: str, bucket: list[str], value: str) -> None:
        bucket.append(value)
        if self._emit_event is not None:
            self._emit_event({"kind": "event", "event": event, "value": value})

    def _rel_from_fspath(self, fspath: str) -> str:
        p = Path(fspath)
        resolved = p.resolve() if p.is_absolute() else (self.rootpath / p).resolve()
        return resolved.relative_to(self.repo_root).as_posix()

    def _check_plugin_origin(self, plugin: object, name: str | None = None) -> None:
        if plugin is self:
            return
        label = name or getattr(plugin, "__name__", None) or type(plugin).__name__
        if self.plugins_frozen and id(plugin) not in self.initial_plugin_ids:
            self._record_violation("forbidden_plugin", self.forbidden_plugins, f"post-configure plugin {label}")
            return
        target = plugin if inspect.ismodule(plugin) or inspect.isclass(plugin) or inspect.isroutine(plugin) else type(plugin)
        try:
            src = inspect.getsourcefile(target) or getattr(target, "__file__", None)
        except (TypeError, OSError):
            src = getattr(target, "__file__", None)
        if not src:
            self._record_violation("forbidden_plugin", self.forbidden_plugins, f"unlocated plugin {label}")
            return
        try:
            p = Path(src).resolve()
        except OSError:
            self._record_violation("forbidden_plugin", self.forbidden_plugins, f"unresolvable plugin {label}")
            return
        if not any(p.is_relative_to(root) for root in self.allowed_plugin_roots):
            display = p.relative_to(self.repo_root).as_posix() if p.is_relative_to(self.repo_root) else str(p)
            self._record_violation("forbidden_plugin", self.forbidden_plugins, f"{label} ({display})")

    def _audit_plugin_manager(self, pluginmanager) -> None:
        for plugin in pluginmanager.get_plugins():
            self._check_plugin_origin(plugin, pluginmanager.get_name(plugin))
        for item in getattr(pluginmanager, "skipped_plugins", ()) or ():
            self._record_violation("skipped_plugin", self.skipped_plugins, str(item))

    def pytest_plugin_registered(self, plugin, plugin_name, manager) -> None:
        self._check_plugin_origin(plugin, plugin_name)

    def pytest_configure(self, config) -> None:
        self.rootpath = Path(config.rootpath).resolve()
        self._audit_plugin_manager(config.pluginmanager)

    def pytest_sessionstart(self, session) -> None:
        # Runs after all built-in configure/sessionstart plugins register and BEFORE any test file is imported.
        self._audit_plugin_manager(session.config.pluginmanager)
        self.initial_plugin_ids = {id(p) for p in session.config.pluginmanager.get_plugins()}
        self.plugins_frozen = True
        self._session_config = session.config
        self._session = session
        self._recorded_marks: dict[int, list[tuple[object, tuple[Path, str, int] | None, tuple[Path, str, int] | None]]] = {}
        self._mark_creation_sites: dict[int, tuple[Path, str, int]] = {}
        self._mark_snapshots = {}
        self._mark_refs: list[object] = []
        self._fn_refs: list[object] = []
        self._guards_active = False
        self._guarded_internal_mods = []
        self._guarded_internal_mod_cls = None
        # Pre-import critical pytest/pluggy internals so every runner/collection/assertion module is loaded & guarded.
        for _critical_mod in (
            "_pytest.runner",
            "_pytest.python",
            "_pytest.main",
            "_pytest.mark",
            "_pytest.mark.structures",
            "_pytest.outcomes",
            "_pytest.reports",
            "_pytest.subtests",
            "_pytest.fixtures",
            "_pytest.nodes",
            "_pytest.skipping",
            "_pytest.capture",
            "_pytest.logging",
            "_pytest.recwarn",
            "_pytest.tmpdir",
            "_pytest.assertion.rewrite",
            "_pytest.assertion.util",
            "pluggy._callers",
            "pluggy._hooks",
            "pluggy._manager",
        ):
            try:
                __import__(_critical_mod)
            except Exception:
                pass
        _rw_mod = sys.modules.get("_pytest.assertion.rewrite")
        self._orig_rewrite_asserts = getattr(_rw_mod, "rewrite_asserts", None) if _rw_mod is not None else None
        self._pytest_mod = sys.modules.get("pytest")
        self._orig_pytest_mod_cls = type(self._pytest_mod) if self._pytest_mod is not None else None
        self._guarded_pytest_mod_cls = None
        self._orig_pytest_mark = getattr(self._pytest_mod, "mark", None)
        self._orig_mark_cls = getattr(self._pytest_mod, "Mark", None)
        self._orig_mark_gen_cls = type(self._orig_pytest_mark) if self._orig_pytest_mark is not None else None
        self._orig_mark_gen_getattr = (
            getattr(self._orig_mark_gen_cls, "__getattr__", None) if self._orig_mark_gen_cls is not None else None
        )
        self._orig_mark_keys = set(vars(self._orig_pytest_mark).keys()) if self._orig_pytest_mark is not None else set()
        self._orig_md_cls = None
        self._guarded_mark_gen_cls = None
        self._guarded_md_cls = None
        self._guarded_mark_cls = None

        if (
            self._pytest_mod is not None
            and self._orig_pytest_mod_cls is not None
            and self._orig_pytest_mark is not None
            and self._orig_mark_gen_cls is not None
            and self._orig_mark_cls is not None
        ):
            sample_dec = self._orig_pytest_mark.parametrize
            self._orig_md_cls = type(sample_dec)
            recorder_self = self
            orig_mg_getattr = self._orig_mark_gen_getattr
            orig_mod_cls = self._orig_pytest_mod_cls
            orig_mg_cls = self._orig_mark_gen_cls
            orig_md_cls = self._orig_md_cls
            orig_mark_cls = self._orig_mark_cls

            def _capture_caller_site(frame) -> tuple[Path, str, int]:
                co = frame.f_code
                try:
                    cpath = Path(co.co_filename).resolve()
                except OSError:
                    cpath = Path(co.co_filename)
                return (cpath, co.co_name, int(frame.f_lineno))

            def _caller_is_trusted_framework(frame) -> bool:
                if frame is None:
                    return False
                raw_fn = getattr(frame.f_code, "co_filename", "")
                if not raw_fn or raw_fn.startswith("<"):
                    return False
                try:
                    fp = Path(raw_fn).resolve()
                except OSError:
                    return False
                if fp == recorder_self._self_file_resolved:
                    return True
                return any(fp.is_relative_to(root) for root in recorder_self.allowed_plugin_roots)

            class _FrozenClassMeta(type):
                def __getattribute__(cls, name):
                    if recorder_self._guards_active and name in _BLOCKED_CLASS_META_ATTRS:
                        if _caller_is_trusted_framework(sys._getframe(1)):
                            return type.__getattribute__(cls, name)
                        cls_name = type.__getattribute__(cls, "__name__")
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            f"Direct class attribute access {cls_name}.{name} is forbidden",
                        )
                        raise AttributeError(f"Direct class attribute access {cls_name}.{name} is forbidden")
                    return type.__getattribute__(cls, name)

                def __setattr__(cls, name, value):
                    if recorder_self._guards_active:
                        cls_name = type.__getattribute__(cls, "__name__")
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            f"Live class mutation of {cls_name}.{name} is forbidden",
                        )
                        raise AttributeError(f"Live class mutation of {cls_name}.{name} is forbidden")
                    return super().__setattr__(name, value)

                def __delattr__(cls, name):
                    if recorder_self._guards_active:
                        cls_name = type.__getattribute__(cls, "__name__")
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            f"Live class deletion of {cls_name}.{name} is forbidden",
                        )
                        raise AttributeError(f"Live class deletion of {cls_name}.{name} is forbidden")
                    return super().__delattr__(name)

            _stdlib_dir = Path(sysconfig.get_paths().get("stdlib", "")).resolve() if sysconfig.get_paths().get("stdlib") else None
            _stdlib_tb_files = (
                {_stdlib_dir / nm for nm in ("traceback.py", "linecache.py", "inspect.py")}
                if _stdlib_dir is not None
                else set()
            )

            def _caller_is_stdlib_tb_reader(frame) -> bool:
                if frame is None or not _stdlib_tb_files:
                    return False
                raw_fn = getattr(frame.f_code, "co_filename", "")
                if not raw_fn or raw_fn.startswith("<"):
                    return False
                try:
                    return Path(raw_fn).resolve() in _stdlib_tb_files
                except OSError:
                    return False

            class _GuardedInternalModule(types.ModuleType, metaclass=_FrozenClassMeta):
                def __getattribute__(mod_self, name):
                    if recorder_self._guards_active and name == "__dict__":
                        caller = sys._getframe(1)
                        if _caller_is_trusted_framework(caller):
                            return types.ModuleType.__getattribute__(mod_self, name)
                        if _caller_is_stdlib_tb_reader(caller):
                            raw_mod_dict = types.ModuleType.__getattribute__(mod_self, name)
                            safe_meta = {
                                k: raw_mod_dict[k]
                                for k in ("__name__", "__file__", "__package__", "__spec__", "__loader__")
                                if k in raw_mod_dict
                            }
                            return types.MappingProxyType(safe_meta)
                        mname = types.ModuleType.__getattribute__(mod_self, "__name__")
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            f"Direct __dict__ access on internal framework module `{mname}` is forbidden",
                        )
                        raise AttributeError(
                            f"Direct __dict__ access on internal framework module `{mname}` is forbidden"
                        )
                    return types.ModuleType.__getattribute__(mod_self, name)

                def __setattr__(mod_self, name, value):
                    if recorder_self._guards_active:
                        mname = types.ModuleType.__getattribute__(mod_self, "__name__")
                        if (
                            mname == "_pytest.assertion.util"
                            and name in _ASSERTION_UTIL_DYNAMIC_ATTRS
                            and _caller_is_trusted_framework(sys._getframe(1))
                        ):
                            return types.ModuleType.__setattr__(mod_self, name, value)
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            f"Live mutation of internal framework module `{mname}.{name}` is forbidden",
                        )
                        raise AttributeError(
                            f"Live mutation of internal framework module `{mname}.{name}` is forbidden"
                        )
                    return types.ModuleType.__setattr__(mod_self, name, value)

                def __delattr__(mod_self, name):
                    if recorder_self._guards_active:
                        mname = types.ModuleType.__getattribute__(mod_self, "__name__")
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            f"Live deletion of internal framework module `{mname}.{name}` is forbidden",
                        )
                        raise AttributeError(
                            f"Live deletion of internal framework module `{mname}.{name}` is forbidden"
                        )
                    return types.ModuleType.__delattr__(mod_self, name)

            class _GuardedPytestModule(orig_mod_cls, metaclass=_FrozenClassMeta):
                def __getattribute__(mod_self, name):
                    if recorder_self._guards_active and name == "__dict__":
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            "Direct __dict__ access on pytest module is forbidden",
                        )
                        raise AttributeError("Direct __dict__ access on pytest module is forbidden")
                    return orig_mod_cls.__getattribute__(mod_self, name)

                def __setattr__(mod_self, name, value):
                    if recorder_self._guards_active:
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            f"Live mutation of pytest.{name} is forbidden",
                        )
                        raise AttributeError(f"Live mutation of pytest.{name} is forbidden")
                    return orig_mod_cls.__setattr__(mod_self, name, value)

                def __delattr__(mod_self, name):
                    if recorder_self._guards_active:
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            f"Live deletion of pytest.{name} is forbidden",
                        )
                        raise AttributeError(f"Live deletion of pytest.{name} is forbidden")
                    return orig_mod_cls.__delattr__(mod_self, name)

            class _GuardedMark(orig_mark_cls, metaclass=_FrozenClassMeta):
                def __getattribute__(m_self, name):
                    if recorder_self._guards_active and name == "__dict__":
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            "Direct __dict__ access on pytest Mark is forbidden",
                        )
                        raise AttributeError("Direct __dict__ access on pytest Mark is forbidden")
                    return object.__getattribute__(m_self, name)

                def __setattr__(m_self, name, value):
                    if recorder_self._guards_active:
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            f"Live mutation of pytest Mark.{name} is forbidden",
                        )
                        raise AttributeError(f"Live mutation of pytest Mark.{name} is forbidden")
                    return object.__setattr__(m_self, name, value)

                def __delattr__(m_self, name):
                    if recorder_self._guards_active:
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            f"Live deletion of pytest Mark.{name} is forbidden",
                        )
                        raise AttributeError(f"Live deletion of pytest Mark.{name} is forbidden")
                    return object.__delattr__(m_self, name)

            def _make_guarded_mark(name, args, kwargs, param_ids_from=None, param_ids_generated=None):
                m = object.__new__(_GuardedMark)
                object.__setattr__(m, "name", name)
                object.__setattr__(m, "args", args)
                object.__setattr__(m, "kwargs", kwargs)
                object.__setattr__(m, "_param_ids_from", param_ids_from)
                object.__setattr__(m, "_param_ids_generated", param_ids_generated)
                return m

            class _GuardedMarkDecorator(orig_md_cls, metaclass=_FrozenClassMeta):
                def __getattribute__(md_self, name):
                    if recorder_self._guards_active and name == "__dict__":
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            "Direct __dict__ access on pytest MarkDecorator is forbidden",
                        )
                        raise AttributeError("Direct __dict__ access on pytest MarkDecorator is forbidden")
                    return object.__getattribute__(md_self, name)

                def __setattr__(md_self, name, value):
                    if recorder_self._guards_active:
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            f"Live mutation of pytest MarkDecorator.{name} is forbidden",
                        )
                        raise AttributeError(f"Live mutation of pytest MarkDecorator.{name} is forbidden")
                    return object.__setattr__(md_self, name, value)

                def __delattr__(md_self, name):
                    if recorder_self._guards_active:
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            f"Live deletion of pytest MarkDecorator.{name} is forbidden",
                        )
                        raise AttributeError(f"Live deletion of pytest MarkDecorator.{name} is forbidden")
                    return object.__delattr__(md_self, name)

                def _with_args_from_frame(md_self, args, kwargs, caller_frame):
                    cur_m = object.__getattribute__(md_self, "mark")
                    m_name = object.__getattribute__(cur_m, "name")
                    cur_args = object.__getattribute__(cur_m, "args")
                    cur_kwargs = object.__getattribute__(cur_m, "kwargs")
                    frozen_args = args
                    frozen_kwargs = dict(kwargs)
                    if m_name == "parametrize":
                        if len(frozen_args) >= 2:
                            try:
                                frozen_args = (frozen_args[0], tuple(frozen_args[1]), *frozen_args[2:])
                            except TypeError:
                                pass
                        if "argvalues" in frozen_kwargs:
                            try:
                                frozen_kwargs["argvalues"] = tuple(frozen_kwargs["argvalues"])
                            except TypeError:
                                pass
                    other_m = _make_guarded_mark(m_name, frozen_args, types.MappingProxyType(dict(frozen_kwargs)))
                    param_ids_from = None
                    if m_name == "parametrize":
                        if "ids" in frozen_kwargs or len(frozen_args) >= 4:
                            param_ids_from = other_m
                        elif "ids" in cur_kwargs or len(cur_args) >= 4:
                            param_ids_from = cur_m
                    merged_args = cur_args + frozen_args
                    if m_name == "parametrize" and len(merged_args) >= 2 and not isinstance(merged_args[1], tuple):
                        try:
                            merged_args = (merged_args[0], tuple(merged_args[1]), *merged_args[2:])
                        except TypeError:
                            pass
                    merged_kwargs = dict(cur_kwargs, **frozen_kwargs)
                    if m_name == "parametrize" and "argvalues" in merged_kwargs and not isinstance(merged_kwargs["argvalues"], tuple):
                        try:
                            merged_kwargs["argvalues"] = tuple(merged_kwargs["argvalues"])
                        except TypeError:
                            pass
                    combined = _make_guarded_mark(
                        m_name,
                        merged_args,
                        types.MappingProxyType(merged_kwargs),
                        param_ids_from=param_ids_from,
                    )
                    recorder_self._mark_creation_sites[id(combined)] = _capture_caller_site(caller_frame)
                    recorder_self._mark_snapshots[id(combined)] = _deep_freeze_value((merged_args, merged_kwargs))
                    recorder_self._mark_refs.append(combined)
                    return _make_guarded_dec(combined)

                def with_args(md_self, *args, **kwargs):
                    return md_self._with_args_from_frame(args, kwargs, sys._getframe(1))

                def __call__(md_self, *args, **kwargs):
                    if len(args) == 1 and not kwargs and isinstance(args[0], types.FunctionType):
                        fn_obj = args[0]
                        cur_m = object.__getattribute__(md_self, "mark")
                        apply_site = _capture_caller_site(sys._getframe(1))
                        creation_site = recorder_self._mark_creation_sites.get(id(cur_m))
                        recorder_self._fn_refs.append(fn_obj)
                        recorder_self._recorded_marks.setdefault(id(fn_obj), []).append(
                            (cur_m, creation_site, apply_site)
                        )
                        raw_existing = getattr(fn_obj, "pytestmark", ())
                        if isinstance(raw_existing, list):
                            existing = list(raw_existing)
                        elif isinstance(raw_existing, tuple):
                            existing = list(raw_existing)
                        elif raw_existing is not None:
                            existing = [raw_existing]
                        else:
                            existing = []
                        fn_obj.pytestmark = [*existing, cur_m]
                        return fn_obj
                    return md_self._with_args_from_frame(args, kwargs, sys._getframe(1))

            def _make_guarded_dec(mark_obj):
                d = object.__new__(_GuardedMarkDecorator)
                object.__setattr__(d, "mark", mark_obj)
                return d

            class _GuardedMarkGenerator(orig_mg_cls, metaclass=_FrozenClassMeta):
                def __getattribute__(mg_self, name):
                    if recorder_self._guards_active and name == "__dict__":
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            "Direct __dict__ access on pytest.mark is forbidden",
                        )
                        raise AttributeError("Direct __dict__ access on pytest.mark is forbidden")
                    return object.__getattribute__(mg_self, name)

                def __setattr__(mg_self, name, value):
                    if recorder_self._guards_active:
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            f"Live mutation of pytest.mark.{name} is forbidden",
                        )
                        raise AttributeError(f"Live mutation of pytest.mark.{name} is forbidden")
                    return object.__setattr__(mg_self, name, value)

                def __delattr__(mg_self, name):
                    if recorder_self._guards_active:
                        recorder_self._record_violation(
                            "collect_failed",
                            recorder_self.collect_failed,
                            f"Live deletion of pytest.mark.{name} is forbidden",
                        )
                        raise AttributeError(f"Live deletion of pytest.mark.{name} is forbidden")
                    return object.__delattr__(mg_self, name)

                def __getattr__(mg_self, name):
                    if orig_mg_getattr is not None:
                        orig_mg_getattr(mg_self, name)
                    base_mark = _make_guarded_mark(name, (), {})
                    return _make_guarded_dec(base_mark)

            self._guarded_pytest_mod_cls = _GuardedPytestModule
            self._guarded_internal_mod_cls = _GuardedInternalModule
            self._guarded_mark_gen_cls = _GuardedMarkGenerator
            self._guarded_md_cls = _GuardedMarkDecorator
            self._guarded_mark_cls = _GuardedMark
            seen_fw_cls_ids: set[int] = set()
            hot_cls_names = {
                "Function",
                "Module",
                "Item",
                "Session",
                "Config",
                "CallInfo",
                "TestReport",
                "CollectReport",
                "SubtestReport",
                "Metafunc",
                "HookCaller",
                "PluginManager",
                "FixtureRequest",
                "FixtureDef",
                "StrictWitnessRecorder",
                "_SafeFixtureProxy",
                "_SafeSequenceFixtureProxy",
                "_SafeMethodProxy",
                "_SafeContextManagerProxy",
            }
            self_mod_names = {"__main__", __name__}
            for mname, mod_obj in list(sys.modules.items()):
                if not isinstance(mod_obj, types.ModuleType):
                    continue
                is_self_mod = mname in self_mod_names
                is_fw = is_self_mod or mname in {"pytest", "pluggy"} or mname.startswith(("_pytest.", "pluggy."))
                if not is_fw:
                    continue
                raw_d = object.__getattribute__(mod_obj, "__dict__")
                for attr_k, attr_v in raw_d.items():
                    if isinstance(attr_v, type) and id(attr_v) not in seen_fw_cls_ids:
                        seen_fw_cls_ids.add(id(attr_v))
                        csnap = {
                            ck: id(cv)
                            for ck, cv in attr_v.__dict__.items()
                            if ck not in _BENIGN_FRAMEWORK_CLS_ATTRS
                        }
                        entry = (f"{mname}.{attr_k}", attr_v, csnap, attr_v.__bases__)
                        self._framework_class_snaps.append(entry)
                        if attr_v.__name__ in hot_cls_names:
                            self._hot_framework_class_snaps.append(entry)
                if type(mod_obj) is types.ModuleType and (
                    is_self_mod or mname == "pluggy" or mname.startswith(("_pytest.", "pluggy."))
                ):
                    snap = {
                        k: id(v)
                        for k, v in raw_d.items()
                        if not (mname == "_pytest.assertion.util" and k in _ASSERTION_UTIL_DYNAMIC_ATTRS)
                    }
                    self._guarded_internal_mods.append((mname, mod_obj, types.ModuleType, snap))
            for _extra_label, _extra_cls in (
                ("__main__._OpaqueProxyMeta", type(_SafeFixtureProxy)),
                ("__main__._SealedMeta", type(type(_SafeFixtureProxy))),
                ("__main__._FrozenClassMeta", _FrozenClassMeta),
                ("__main__._GuardedPytestModule", _GuardedPytestModule),
                ("__main__._GuardedInternalModule", _GuardedInternalModule),
                ("__main__._GuardedMarkGenerator", _GuardedMarkGenerator),
                ("__main__._GuardedMarkDecorator", _GuardedMarkDecorator),
                ("__main__._GuardedMark", _GuardedMark),
            ):
                if id(_extra_cls) not in seen_fw_cls_ids:
                    seen_fw_cls_ids.add(id(_extra_cls))
                    _ex_dict = type.__getattribute__(_extra_cls, "__dict__")
                    _ex_bases = type.__getattribute__(_extra_cls, "__bases__")
                    _ex_snap = {
                        ck: id(cv)
                        for ck, cv in _ex_dict.items()
                        if ck not in _BENIGN_FRAMEWORK_CLS_ATTRS
                    }
                    _ex_entry = (_extra_label, _extra_cls, _ex_snap, _ex_bases)
                    self._framework_class_snaps.append(_ex_entry)
                    self._hot_framework_class_snaps.append(_ex_entry)
            self._guards_active = True
            object.__setattr__(self._pytest_mod, "__class__", _GuardedPytestModule)
            object.__setattr__(self._orig_pytest_mark, "__class__", _GuardedMarkGenerator)
            for _mname, mod_obj, _orig_cls, _snap in self._guarded_internal_mods:
                object.__setattr__(mod_obj, "__class__", _GuardedInternalModule)

    def _audit_framework_classes(self, *, hot_only: bool = False) -> None:
        entries = self._hot_framework_class_snaps if hot_only else self._framework_class_snaps
        for label, cls_obj, snap, bases in entries:
            cls_dict = type.__getattribute__(cls_obj, "__dict__")
            cls_bases = type.__getattribute__(cls_obj, "__bases__")
            cur = {
                ck: id(cv)
                for ck, cv in cls_dict.items()
                if ck not in _BENIGN_FRAMEWORK_CLS_ATTRS
            }
            if cur != snap or cls_bases != bases:
                changed = sorted(
                    (set(cur.keys()) ^ set(snap.keys()))
                    | {k for k in cur if k in snap and cur[k] != snap[k]}
                )
                self._record_violation(
                    "collect_failed",
                    self.collect_failed,
                    f"Framework class `{label}` was mutated at runtime: {changed}",
                )

    def _wrap_fixture_arg(self, arg_name: str, arg_val: object) -> object:
        if arg_name == "caplog":
            return _SafeFixtureProxy(arg_val, _CAPLOG_PUBLIC_ATTRS)
        if arg_name == "subtests":
            return _SafeFixtureProxy(arg_val, _SUBTESTS_PUBLIC_ATTRS)
        if arg_name in {"capsys", "capfd", "capsysbinary", "capfdbinary", "capteesys"}:
            return _SafeFixtureProxy(arg_val, _CAPSYS_PUBLIC_ATTRS)
        if arg_name == "recwarn":
            return _SafeSequenceFixtureProxy(arg_val, _RECWARN_PUBLIC_ATTRS)
        if arg_name in {"tmp_path_factory", "tmpdir_factory"}:
            return _SafeFixtureProxy(arg_val, _TMPFACTORY_PUBLIC_ATTRS)
        # Proxy framework-origin callable fixtures (e.g. record_property, record_xml_attribute, record_testsuite_property)
        if callable(arg_val) and not isinstance(arg_val, (type, _SafeMethodProxy, _SafeFixtureProxy)):
            fn_obj = getattr(arg_val, "__func__", arg_val)
            co = getattr(fn_obj, "__code__", None)
            fn_src = getattr(co, "co_filename", None) if co is not None else None
            if isinstance(fn_src, str) and fn_src and not fn_src.startswith("<"):
                try:
                    if any(Path(fn_src).resolve().is_relative_to(root) for root in self.allowed_plugin_roots):
                        return _SafeMethodProxy(arg_val)
                except OSError:
                    pass
        # Defense-in-depth: proxy any other framework-defined fixture object (excluding plain Path / primitives)
        val_cls = type(arg_val)
        if val_cls not in {Path, str, bytes, int, float, bool, type(None), list, tuple, dict, set, _SafeFixtureProxy, _SafeSequenceFixtureProxy, _SafeMethodProxy, _SafeContextManagerProxy}:
            try:
                src = inspect.getsourcefile(val_cls) or inspect.getfile(val_cls)
            except (TypeError, OSError):
                src = None
            if src:
                try:
                    sp = Path(src).resolve()
                    if any(sp.is_relative_to(root) for root in self.allowed_plugin_roots):
                        return _SafeFixtureProxy(arg_val, None)
                except OSError:
                    pass
        return arg_val

    def pytest_pyfunc_call(self, pyfuncitem) -> object | None:
        # Enforce verified AST bytecode identity, frozen parametrize args, safe fixture proxies,
        # framework class integrity, session.items immutability, and non-None return rejection directly.
        if not self._caller_is_internal_or_framework(sys._getframe(1)):
            self._record_violation("failed", self.failed, "Unauthorized direct call to pytest_pyfunc_call")
            raise RuntimeError("Unauthorized direct call to pytest_pyfunc_call")
        self._audit_framework_classes(hot_only=True)
        if (
            self._session is not None
            and self._collected_items_snapshot is not None
            and tuple(getattr(self._session, "items", ())) != self._collected_items_snapshot
        ):
            self._record_violation(
                "failed",
                self.failed,
                f"{pyfuncitem.nodeid} (session.items was mutated during test execution)",
            )
            raise AssertionError("session.items was mutated during test execution")
        testfunction = pyfuncitem.obj
        rel = self.nodeid_to_rel.get(pyfuncitem.nodeid)
        if not rel:
            rel = Path(pyfuncitem.path).resolve().relative_to(self.repo_root).as_posix()
        _, _, func_part = pyfuncitem.nodeid.partition("::")
        base_func = func_part.split("[", 1)[0]
        expected_entry = self._verified_test_fns.get((rel, base_func))
        if expected_entry is None:
            self._record_violation(
                "failed",
                self.failed,
                f"{pyfuncitem.nodeid} (test function missing verified AST bytecode record)",
            )
            raise AssertionError(f"Unverified test function {pyfuncitem.nodeid}")
        exp_fn, exp_fp, exp_globals, exp_has_decs, exp_param_names = expected_entry
        allowed_fn_attrs = {"pytestmark"} if exp_has_decs else set()
        if (
            testfunction is not exp_fn
            or not isinstance(testfunction, types.FunctionType)
            or hasattr(testfunction, "__wrapped__")
            or hasattr(testfunction, "__signature__")
            or not (set(vars(testfunction).keys()) <= allowed_fn_attrs)
            or testfunction.__closure__ is not None
            or testfunction.__globals__ is not exp_globals
            or testfunction.__defaults__ is not None
            or testfunction.__kwdefaults__ is not None
            or self._fn_code_fingerprint(testfunction.__code__) != exp_fp
            or set(pyfuncitem._fixtureinfo.argnames) != exp_param_names
        ):
            self._record_violation(
                "failed",
                self.failed,
                f"{pyfuncitem.nodeid} (test function bytecode/globals/signature/defaults mutated before execution)",
            )
            raise AssertionError(f"Mutated test function detected for {pyfuncitem.nodeid}")
        funcargs = pyfuncitem.funcargs
        expected_params = self._item_param_snapshots.get(pyfuncitem.nodeid, {})
        indirect_params = self._item_indirect_params.get(pyfuncitem.nodeid, frozenset())
        cs = getattr(pyfuncitem, "callspec", None)
        for pname, psnap in expected_params.items():
            if pname not in indirect_params and (pname not in funcargs or self._fn_deep_freeze_value(funcargs[pname]) != psnap):
                self._record_violation(
                    "failed",
                    self.failed,
                    f"{pyfuncitem.nodeid} (parametrized argument `{pname}` was mutated before execution)",
                )
                raise AssertionError(f"Mutated parametrize argument `{pname}` for {pyfuncitem.nodeid}")
            if cs is not None and (pname not in cs.params or self._fn_deep_freeze_value(cs.params[pname]) != psnap):
                self._record_violation(
                    "failed",
                    self.failed,
                    f"{pyfuncitem.nodeid} (callspec.params[`{pname}`] was mutated before execution)",
                )
                raise AssertionError(f"Mutated callspec.params[`{pname}`] for {pyfuncitem.nodeid}")
        testargs = {
            arg: (
                funcargs[arg]
                if (arg in expected_params and arg not in indirect_params)
                else self._wrap_fixture_arg(arg, funcargs[arg])
            )
            for arg in pyfuncitem._fixtureinfo.argnames
        }
        result = testfunction(**testargs)
        if hasattr(result, "__await__") or hasattr(result, "__aiter__"):
            self._record_violation("failed", self.failed, f"{pyfuncitem.nodeid} (returned async/awaitable object)")
            raise AssertionError(f"Async/awaitable return value forbidden in {pyfuncitem.nodeid}")
        if result is not None:
            self._record_violation(
                "failed",
                self.failed,
                f"{pyfuncitem.nodeid} (returned non-None value: {type(result).__name__})",
            )
            raise AssertionError(
                f"Test {pyfuncitem.nodeid} returned non-None value ({type(result).__name__}); use assert instead of return"
            )
        if self._on_pyfunc_pass is not None:
            self._on_pyfunc_pass(pyfuncitem.nodeid)
        return True

    def pytest_collectstart(self, collector) -> None:
        if type(collector).__name__ == "Module":
            self._module_collectors.append(collector)

    def pytest_collectreport(self, report) -> None:
        if report.skipped:
            self._record_violation("collect_skipped", self.collect_skipped, report.nodeid)
        elif report.failed:
            self._record_violation("collect_failed", self.collect_failed, report.nodeid)

    def pytest_deselected(self, items) -> None:
        for item in items:
            self._record_violation("deselected", self.deselected, item.nodeid)

    def _is_repo_local_type(self, cls_obj: type) -> bool:
        if cls_obj is object:
            return False
        try:
            if cls_obj is not unittest.TestCase and issubclass(cls_obj, unittest.TestCase):
                return True
        except TypeError:
            pass
        # Check if any method/callable defined directly on the class originates from repo_root or dynamic exec (<string>)
        try:
            cls_dict = cls_obj.__dict__
        except Exception:
            cls_dict = {}
        for attr_val in cls_dict.values():
            fn = attr_val
            if isinstance(fn, (staticmethod, classmethod)):
                fn = fn.__func__
            elif isinstance(fn, property):
                fn = fn.fget
            co = getattr(fn, "__code__", None)
            if co is not None and isinstance(co.co_filename, str) and co.co_filename:
                if co.co_filename.startswith("<"):
                    return True
                try:
                    if Path(co.co_filename).resolve().is_relative_to(self.repo_root):
                        return True
                except OSError:
                    pass
        # Verify __module__ authenticity unconditionally (forged __module__ like "json", "builtins", or nonexistent fails identity!)
        mod_name = getattr(cls_obj, "__module__", "")
        if not isinstance(mod_name, str) or not mod_name:
            return True
        claimed_mod = sys.modules.get(mod_name)
        if claimed_mod is None:
            return True
        qual = getattr(cls_obj, "__qualname__", "") or getattr(cls_obj, "__name__", "")
        resolved_obj: object = claimed_mod
        for part in qual.split("."):
            resolved_obj = getattr(resolved_obj, part, None)
            if resolved_obj is None:
                break
        if resolved_obj is not cls_obj and getattr(claimed_mod, getattr(cls_obj, "__name__", ""), None) is not cls_obj:
            return True
        base_src = None
        try:
            base_src = inspect.getsourcefile(cls_obj) or inspect.getfile(cls_obj)
        except (TypeError, OSError):
            base_src = getattr(claimed_mod, "__file__", None)
        if not base_src:
            return False
        try:
            return Path(base_src).resolve().is_relative_to(self.repo_root)
        except OSError:
            return False

    def _audit_pytest_mark_integrity(self) -> None:
        if self._pytest_mod is None or self._orig_pytest_mark is None:
            return
        if sys.modules.get("pytest") is not self._pytest_mod:
            self._record_violation(
                "collect_failed",
                self.collect_failed,
                "sys.modules['pytest'] was replaced at runtime",
            )
            return
        if self._guarded_pytest_mod_cls is not None and type(self._pytest_mod) is not self._guarded_pytest_mod_cls:
            self._record_violation(
                "collect_failed",
                self.collect_failed,
                "pytest module guard class was removed or replaced at runtime",
            )
        cur_mark = getattr(self._pytest_mod, "mark", None)
        if cur_mark is not self._orig_pytest_mark:
            self._record_violation(
                "collect_failed",
                self.collect_failed,
                "pytest.mark was replaced at runtime",
            )
            return
        if (
            (self._guarded_mark_gen_cls is not None and type(cur_mark) is not self._guarded_mark_gen_cls)
            or getattr(self._orig_mark_gen_cls, "__getattr__", None) is not self._orig_mark_gen_getattr
        ):
            self._record_violation(
                "collect_failed",
                self.collect_failed,
                "pytest.mark generator guard class or hooks were mutated at runtime",
            )
        cur_vars = object.__getattribute__(cur_mark, "__dict__")
        if "parametrize" in cur_vars or set(cur_vars.keys()) != self._orig_mark_keys:
            self._record_violation(
                "collect_failed",
                self.collect_failed,
                f"pytest.mark instance attributes were mutated at runtime: {sorted(cur_vars.keys())}",
            )
        for mname, mod_obj, _orig_cls, snap in self._guarded_internal_mods:
            if sys.modules.get(mname) is not mod_obj:
                self._record_violation(
                    "collect_failed",
                    self.collect_failed,
                    f"sys.modules[{mname!r}] was replaced at runtime",
                )
                continue
            if self._guarded_internal_mod_cls is not None and type(mod_obj) is not self._guarded_internal_mod_cls:
                self._record_violation(
                    "collect_failed",
                    self.collect_failed,
                    f"Internal framework module guard on `{mname}` was removed at runtime",
                )
            cur_d = object.__getattribute__(mod_obj, "__dict__")
            cur_snap = {
                k: id(v)
                for k, v in cur_d.items()
                if not (mname == "_pytest.assertion.util" and k in _ASSERTION_UTIL_DYNAMIC_ATTRS)
            }
            if cur_snap != snap:
                changed_keys = sorted(set(cur_snap.keys()) ^ set(snap.keys()) | {k for k in cur_snap if k in snap and cur_snap[k] != snap[k]})
                self._record_violation(
                    "collect_failed",
                    self.collect_failed,
                    f"Internal framework module `{mname}` attributes were mutated at runtime: {changed_keys}",
                )
        self._audit_framework_classes(hot_only=False)

    def _scan_loaded_audit_modules(self) -> None:
        audits_root = (self.repo_root / "audits").resolve()
        for _mod_name, loaded_mod in list(sys.modules.items()):
            mod_file = getattr(loaded_mod, "__file__", None)
            if not isinstance(mod_file, str) or not mod_file:
                continue
            try:
                mf_resolved = Path(mod_file).resolve()
                if not mf_resolved.is_relative_to(audits_root):
                    continue
                mf_rel = mf_resolved.relative_to(self.repo_root).as_posix()
            except (OSError, ValueError):
                continue
            loaded_vars = vars(loaded_mod)
            if self._pytest_mod is not None and "pytest" in loaded_vars and loaded_vars["pytest"] is not self._pytest_mod:
                self._record_violation(
                    "collect_failed",
                    self.collect_failed,
                    f"{mf_rel} (module `pytest` binding was replaced at runtime)",
                )
            self._scan_forbidden_types(mf_rel, loaded_vars, set())

    def _scan_forbidden_types(
        self,
        origin_label: str,
        namespace: dict[str, object],
        seen_ids: set[int],
    ) -> None:
        """Recursively reject any repo-local Test*/test*/unittest.TestCase class or class test* attribute."""
        stack: list[tuple[str, object]] = list(namespace.items())
        while stack:
            attr_name, attr_val = stack.pop()
            if not isinstance(attr_val, type) or id(attr_val) in seen_ids:
                continue
            seen_ids.add(id(attr_val))
            if not self._is_repo_local_type(attr_val):
                continue
            if issubclass(attr_val, unittest.TestCase):
                self._record_violation(
                    "collect_failed",
                    self.collect_failed,
                    f"{origin_label}::{attr_name} (unittest.TestCase subclasses are forbidden; use flat top-level def test_* functions)",
                )
            elif (
                attr_name.startswith("Test")
                or attr_name.startswith("test")
                or attr_val.__name__.startswith("Test")
                or attr_val.__name__.startswith("test")
            ):
                self._record_violation(
                    "collect_failed",
                    self.collect_failed,
                    f"{origin_label}::{attr_name} (Test*/test* classes are forbidden; use flat top-level def test_* functions)",
                )
            for base in attr_val.__mro__:
                if not self._is_repo_local_type(base):
                    continue
                for sub_name, sub_val in base.__dict__.items():
                    if isinstance(sub_val, type) and id(sub_val) not in seen_ids:
                        stack.append((f"{attr_name}.{sub_name}", sub_val))
                    elif (sub_name.startswith("test") or sub_name == "runTest") and callable(sub_val):
                        self._record_violation(
                            "collect_failed",
                            self.collect_failed,
                            f"{origin_label}::{attr_name}.{sub_name} (test*/runTest callable attribute inside class is forbidden)",
                        )

    def pytest_collection_finish(self, session) -> None:
        if not self._caller_is_internal_or_framework(sys._getframe(1)):
            self._record_violation("collect_failed", self.collect_failed, "Unauthorized direct call to pytest_collection_finish")
            raise RuntimeError("Unauthorized direct call to pytest_collection_finish")
        self._audit_plugin_manager(session.config.pluginmanager)
        self._collected_items_snapshot = tuple(session.items)
        self.collected_nodeids = [item.nodeid for item in session.items]
        counts: dict[str, int] = {}
        for item in session.items:
            rel = Path(item.path).resolve().relative_to(self.repo_root).as_posix()
            self.nodeid_to_rel[item.nodeid] = rel
            counts[rel] = counts.get(rel, 0) + 1
            _, _, func_part = item.nodeid.partition("::")
            if func_part:
                self.collected_symbols.add((rel, func_part.split("[", 1)[0]))
            fi = getattr(item, "_fixtureinfo", None)
            if fi is None:
                for fx in getattr(item, "fixturenames", ()) or ():
                    if fx in FORBIDDEN_PYTEST_FIXTURES:
                        self._record_violation(
                            "collect_failed",
                            self.collect_failed,
                            f"{item.nodeid} (forbidden fixture {fx})",
                        )
            else:
                for fx in getattr(fi, "initialnames", ()) or ():
                    if fx in FORBIDDEN_PYTEST_FIXTURES:
                        self._record_violation(
                            "collect_failed",
                            self.collect_failed,
                            f"{item.nodeid} (forbidden fixture {fx})",
                        )
                name2defs = getattr(fi, "name2fixturedefs", None) or {}
                for fx_name in getattr(item, "fixturenames", ()) or ():
                    for fdef in name2defs.get(fx_name, ()) or ():
                        func = getattr(fdef, "func", None)
                        origin_allowed = False
                        if func is not None:
                            src = None
                            try:
                                src = inspect.getsourcefile(func) or inspect.getfile(func)
                            except (TypeError, OSError):
                                code_obj = getattr(func, "__code__", None)
                                src = getattr(code_obj, "co_filename", None) if code_obj is not None else None
                            if src:
                                try:
                                    fp = Path(src).resolve()
                                    origin_allowed = any(fp.is_relative_to(root) for root in self.allowed_plugin_roots)
                                except OSError:
                                    origin_allowed = False
                        if not origin_allowed:
                            if func is not None and (hasattr(func, "__signature__") or hasattr(func, "__wrapped__")):
                                self._record_violation(
                                    "collect_failed",
                                    self.collect_failed,
                                    f"{item.nodeid} (user fixture {fx_name} must not define __signature__ or __wrapped__)",
                                )
                            for arg_fx in getattr(fdef, "argnames", ()) or ():
                                if arg_fx in FORBIDDEN_PYTEST_FIXTURES:
                                    self._record_violation(
                                        "collect_failed",
                                        self.collect_failed,
                                        f"{item.nodeid} (user fixture {fx_name} requests forbidden fixture {arg_fx})",
                                    )
                            if func is not None and id(fdef) not in self._wrapped_user_fdef_ids:
                                self._wrapped_user_fdef_ids.add(id(fdef))
                                orig_user_fx = func
                                wrap_arg = self._wrap_fixture_arg
                                if inspect.isgeneratorfunction(orig_user_fx):
                                    def _proxied_gen_fixture(*_args, _orig=orig_user_fx, _wrap=wrap_arg, **_kw):
                                        wrapped_kw = {k: _wrap(k, v) for k, v in _kw.items()}
                                        return (yield from _orig(*_args, **wrapped_kw))
                                    fdef.func = _proxied_gen_fixture
                                else:
                                    def _proxied_user_fixture(*_args, _orig=orig_user_fx, _wrap=wrap_arg, **_kw):
                                        wrapped_kw = {k: _wrap(k, v) for k, v in _kw.items()}
                                        return _orig(*_args, **wrapped_kw)
                                    fdef.func = _proxied_user_fixture
        self._audit_pytest_mark_integrity()
        self.collected_files = counts
        # Flat-function runtime parity audit:
        # 1. Every collected item must be a flat top-level function (no class-based items).
        # 2. Every collected test_*.py module must have zero repo-local Test*/test*/unittest.TestCase types,
        #    zero uncollected test*/runTest callables, and exact unwrapped bytecode/object/pytestmark identity
        #    for every declared def test_*.
        # 3. Every loaded module under audits/ in sys.modules must contain zero forbidden types/class test attrs.
        seen_mod_rels: set[str] = set()
        collected_items_by_sym: dict[tuple[str, str], list[object]] = {}
        for item in session.items:
            rel = self.nodeid_to_rel.get(item.nodeid, "")
            _, _, func_part = item.nodeid.partition("::")
            if "::" in func_part.split("[", 1)[0]:
                self._record_violation(
                    "collect_failed",
                    self.collect_failed,
                    f"{item.nodeid} (class-based pytest items are forbidden; use flat top-level def test_* functions)",
                )
            elif rel and func_part:
                collected_items_by_sym.setdefault((rel, func_part.split("[", 1)[0]), []).append(item)
            iter_markers_fn = getattr(item, "iter_markers", None)
            if callable(iter_markers_fn):
                for mk in iter_markers_fn():
                    mk_name = getattr(mk, "name", "")
                    if mk_name != "parametrize":
                        self._record_violation(
                            "collect_failed",
                            self.collect_failed,
                            f"{item.nodeid} (forbidden non-parametrize pytest marker `{mk_name}`)",
                        )
            listchain_fn = getattr(item, "listchain", None)
            if not callable(listchain_fn):
                continue
            for col in listchain_fn():
                if type(col).__name__ == "Module":
                    self._module_collectors.append(col)

        for mod_col in self._module_collectors:
            mod_path = getattr(mod_col, "path", None)
            if mod_path is None:
                continue
            try:
                mod_resolved = Path(mod_path).resolve()
                mod_rel = mod_resolved.relative_to(self.repo_root).as_posix()
            except (OSError, ValueError):
                continue
            if mod_rel in seen_mod_rels:
                continue
            seen_mod_rels.add(mod_rel)
            try:
                mod_obj = getattr(mod_col, "obj", None)
            except Exception:
                continue
            if mod_obj is None:
                continue
            mod_vars = vars(mod_obj)
            if self._pytest_mod is not None and "pytest" in mod_vars and mod_vars["pytest"] is not self._pytest_mod:
                self._record_violation(
                    "collect_failed",
                    self.collect_failed,
                    f"{mod_rel} (module `pytest` binding was replaced at runtime)",
                )
            if "pytestmark" in mod_vars:
                self._record_violation(
                    "collect_failed",
                    self.collect_failed,
                    f"{mod_rel} (module-level `pytestmark` is forbidden)",
                )
            self._scan_forbidden_types(mod_rel, mod_vars, set())
            for attr_name, attr_val in mod_vars.items():
                if isinstance(attr_val, type):
                    continue
                if type(attr_val).__name__ == "FixtureFunctionDefinition":
                    if hasattr(attr_val, "__signature__"):
                        self._record_violation(
                            "collect_failed",
                            self.collect_failed,
                            f"{mod_rel}::{attr_name} (user fixture wrapper must not define __signature__)",
                        )
                if (attr_name.startswith("test") or attr_name == "runTest") and callable(attr_val):
                    if (mod_rel, attr_name) not in self.collected_symbols:
                        self._record_violation(
                            "collect_failed",
                            self.collect_failed,
                            f"{mod_rel}::{attr_name} (uncollected callable test*/runTest attribute in test module)",
                        )
            try:
                mod_bytes = mod_resolved.read_bytes()
                mod_tree = self._fn_ast_parse(mod_bytes, filename=str(mod_resolved))
            except (OSError, SyntaxError):
                continue
            compiled_test_cos: dict[tuple[str, int], types.CodeType] = {}
            try:
                rw_tree = self._fn_ast_parse(mod_bytes, filename=str(mod_resolved))
                if (
                    self._orig_rewrite_asserts is not None
                    and self._session_config is not None
                    and getattr(self._session_config, "getoption", lambda *_a, **_kw: "rewrite")("assertmode", "rewrite") == "rewrite"
                ):
                    self._orig_rewrite_asserts(rw_tree, mod_bytes, str(mod_resolved), self._session_config)
                compiled_mod = self._fn_compile(rw_tree, str(mod_resolved), "exec", flags=0, dont_inherit=True, optimize=0)
                for co_item in compiled_mod.co_consts:
                    if isinstance(co_item, types.CodeType) and co_item.co_name == co_item.co_qualname:
                        compiled_test_cos[(co_item.co_name, co_item.co_firstlineno)] = co_item
            except Exception as exc:
                self._record_violation(
                    "collect_failed",
                    self.collect_failed,
                    f"{mod_rel} (failed to compile AST for bytecode verification: {exc})",
                )
            for stmt in mod_tree.body:
                if isinstance(stmt, ast.FunctionDef) and stmt.name.startswith("test_"):
                    rt_fn = mod_vars.get(stmt.name)
                    allowed_fn_attrs = {"pytestmark"} if stmt.decorator_list else set()
                    if (
                        not isinstance(rt_fn, types.FunctionType)
                        or hasattr(rt_fn, "__wrapped__")
                        or hasattr(rt_fn, "__signature__")
                        or not (set(vars(rt_fn).keys()) <= allowed_fn_attrs)
                    ):
                        self._record_violation(
                            "collect_failed",
                            self.collect_failed,
                            f"{mod_rel}::{stmt.name} (declared test function was wrapped, replaced, or given forbidden attributes/__signature__ at runtime)",
                        )
                        continue
                    code_obj = getattr(rt_fn, "__code__", None)
                    valid_lines = (
                        {stmt.lineno, stmt.decorator_list[0].lineno}
                        if stmt.decorator_list
                        else {stmt.lineno}
                    )
                    expected_co = None
                    for vl in valid_lines:
                        if (stmt.name, vl) in compiled_test_cos:
                            expected_co = compiled_test_cos[(stmt.name, vl)]
                            break
                    code_ok = False
                    expected_fp = None
                    if (
                        code_obj is not None
                        and expected_co is not None
                        and rt_fn.__closure__ is None
                        and rt_fn.__globals__ is mod_vars
                        and code_obj.co_name == stmt.name
                        and code_obj.co_firstlineno in valid_lines
                    ):
                        try:
                            if Path(code_obj.co_filename).resolve() == mod_resolved:
                                expected_fp = self._fn_code_fingerprint(expected_co)
                                code_ok = self._fn_code_fingerprint(code_obj) == expected_fp
                        except OSError:
                            code_ok = False
                    if not code_ok:
                        self._record_violation(
                            "collect_failed",
                            self.collect_failed,
                            f"{mod_rel}::{stmt.name} (runtime function bytecode/globals/closure does not match compiled AST body at line {stmt.lineno})",
                        )
                    defaults_ok = (
                        not stmt.args.defaults
                        and not any(d is not None for d in stmt.args.kw_defaults)
                        and stmt.args.vararg is None
                        and stmt.args.kwarg is None
                        and rt_fn.__defaults__ is None
                        and rt_fn.__kwdefaults__ is None
                    )
                    if not defaults_ok:
                        self._record_violation(
                            "collect_failed",
                            self.collect_failed,
                            f"{mod_rel}::{stmt.name} (default arguments, *args/**kwargs, or mutated __defaults__/__kwdefaults__ are forbidden on def test_*)",
                        )
                    exp_param_names = (
                        frozenset(code_obj.co_varnames[: code_obj.co_argcount + code_obj.co_kwonlyargcount])
                        if code_obj is not None
                        else frozenset()
                    )
                    if code_ok and defaults_ok and expected_fp is not None:
                        self._verified_test_fns[(mod_rel, stmt.name)] = (
                            rt_fn,
                            expected_fp,
                            mod_vars,
                            bool(stmt.decorator_list),
                            exp_param_names,
                        )
                    sym_items = collected_items_by_sym.get((mod_rel, stmt.name), [])
                    for item in sym_items:
                        if getattr(item, "obj", None) is not rt_fn:
                            self._record_violation(
                                "collect_failed",
                                self.collect_failed,
                                f"{mod_rel}::{stmt.name} (collected pytest item object does not match declared function)",
                            )
                            break
                        item_fi = getattr(item, "_fixtureinfo", None)
                        if item_fi is None or set(getattr(item_fi, "argnames", ())) != exp_param_names:
                            self._record_violation(
                                "collect_failed",
                                self.collect_failed,
                                f"{mod_rel}::{stmt.name} (collected pytest item argnames do not match declared test parameters)",
                            )
                            break
                        cs = getattr(item, "callspec", None)
                        if cs is not None and isinstance(getattr(cs, "params", None), dict):
                            self._item_param_snapshots[item.nodeid] = {
                                pk: self._fn_deep_freeze_value(pv) for pk, pv in cs.params.items()
                            }
                    actual_marks = list(getattr(rt_fn, "pytestmark", ()))
                    recorded_marks = list(self._recorded_marks.get(id(rt_fn), ()))
                    if not stmt.decorator_list:
                        if actual_marks:
                            self._record_violation(
                                "collect_failed",
                                self.collect_failed,
                                f"{mod_rel}::{stmt.name} (unexpected pytestmark attached to undecorated test function)",
                            )
                        if len(sym_items) != 1:
                            self._record_violation(
                                "collect_failed",
                                self.collect_failed,
                                f"{mod_rel}::{stmt.name} (undecorated test collected {len(sym_items)} items, expected 1)",
                            )
                    else:
                        marks_valid = (
                            len(actual_marks) == len(stmt.decorator_list)
                            and len(recorded_marks) == len(stmt.decorator_list)
                        )
                        if marks_valid:
                            for a, rec_entry, ast_dec in zip(
                                actual_marks, recorded_marks, reversed(stmt.decorator_list)
                            ):
                                rec_mark, creation_site, apply_site = rec_entry
                                dec_start = ast_dec.lineno
                                dec_end = getattr(ast_dec, "end_lineno", None) or dec_start
                                saved_snap = self._mark_snapshots.get(id(rec_mark))
                                cur_snap = self._fn_deep_freeze_value((getattr(a, "args", ()), getattr(a, "kwargs", {})))
                                if (
                                    a is not rec_mark
                                    or (
                                        self._guarded_mark_cls is not None
                                        and type(a) is not self._guarded_mark_cls
                                    )
                                    or getattr(a, "name", None) != "parametrize"
                                    or saved_snap is None
                                    or cur_snap != saved_snap
                                    or creation_site is None
                                    or creation_site[0] != mod_resolved
                                    or creation_site[1] != "<module>"
                                    or not (dec_start <= creation_site[2] <= dec_end)
                                    or apply_site is None
                                    or apply_site[0] != mod_resolved
                                    or apply_site[1] != "<module>"
                                    or not (dec_start <= apply_site[2] <= dec_end or apply_site[2] == stmt.lineno)
                                ):
                                    marks_valid = False
                                    break
                        if not marks_valid:
                            self._record_violation(
                                "collect_failed",
                                self.collect_failed,
                                f"{mod_rel}::{stmt.name} (runtime pytestmark objects do not match genuine @pytest.mark.parametrize decorators)",
                            )
                        else:
                            expected_cases, indirect_names, p_err = self._fn_expected_parametrize_cases(actual_marks)
                            if p_err or expected_cases is None:
                                self._record_violation(
                                    "collect_failed",
                                    self.collect_failed,
                                    f"{mod_rel}::{stmt.name} (invalid @pytest.mark.parametrize specification: {p_err})",
                                )
                            elif len(sym_items) != len(expected_cases):
                                self._record_violation(
                                    "collect_failed",
                                    self.collect_failed,
                                    f"{mod_rel}::{stmt.name} (collected {len(sym_items)} parametrized items, expected {len(expected_cases)})",
                                )
                            else:
                                for item in sym_items:
                                    self._item_indirect_params[item.nodeid] = indirect_names
                                expected_keys = sorted(expected_cases[0].keys())
                                exp_multiset = sorted(
                                    (tuple((k, c[k]) for k in expected_keys) for c in expected_cases),
                                    key=repr,
                                )
                                actual_multiset = []
                                for item in sym_items:
                                    item_snaps = self._item_param_snapshots.get(item.nodeid, {})
                                    actual_multiset.append(
                                        tuple((k, item_snaps.get(k)) for k in expected_keys)
                                    )
                                actual_multiset.sort(key=repr)
                                if actual_multiset != exp_multiset:
                                    self._record_violation(
                                        "collect_failed",
                                        self.collect_failed,
                                        f"{mod_rel}::{stmt.name} (collected callspec.params multiset does not match @pytest.mark.parametrize specification)",
                                    )

        self._scan_loaded_audit_modules()

    def pytest_sessionfinish(self, session, exitstatus) -> None:
        if not self._caller_is_internal_or_framework(sys._getframe(1)):
            self._record_violation("failed", self.failed, "Unauthorized direct call to pytest_sessionfinish")
            raise RuntimeError("Unauthorized direct call to pytest_sessionfinish")
        if (
            self._collected_items_snapshot is not None
            and tuple(getattr(session, "items", ())) != self._collected_items_snapshot
        ):
            self._record_violation("failed", self.failed, "session.items was mutated before pytest_sessionfinish")
        self._audit_plugin_manager(session.config.pluginmanager)
        self._audit_pytest_mark_integrity()
        self._scan_loaded_audit_modules()
        self._guards_active = False
        if self._pytest_mod is not None and self._orig_pytest_mod_cls is not None:
            object.__setattr__(self._pytest_mod, "__class__", self._orig_pytest_mod_cls)
        if self._orig_pytest_mark is not None and self._orig_mark_gen_cls is not None:
            object.__setattr__(self._orig_pytest_mark, "__class__", self._orig_mark_gen_cls)
        for _mname, mod_obj, orig_cls, _snap in self._guarded_internal_mods:
            object.__setattr__(mod_obj, "__class__", orig_cls)
        self.session_finished = True
        self.session_exitstatus = int(exitstatus)
        self.session_shouldstop = bool(getattr(session, "shouldstop", False))

    def pytest_runtest_logreport(self, report) -> None:
        if not self._caller_is_internal_or_framework(sys._getframe(1)):
            self._record_violation("failed", self.failed, "Unauthorized direct call to pytest_runtest_logreport")
            raise RuntimeError("Unauthorized direct call to pytest_runtest_logreport")
        # Handle xfail/xpass (pytest marks xfail as skipped+wasxfail and xpass as passed+wasxfail)
        if getattr(report, "wasxfail", None) is not None:
            self._record_violation("xfailed", self.xfailed, report.nodeid)
            return
        is_subtest = getattr(report, "context", None) is not None
        if report.when == "call":
            if report.passed:
                if not is_subtest:
                    self.call_passed.add(report.nodeid)
                    self.passed_nodeids.append(report.nodeid)
                    fspath, _, func_part = report.nodeid.partition("::")
                    rel = self.nodeid_to_rel.get(report.nodeid) or self._rel_from_fspath(fspath)
                    base_func = func_part.split("[", 1)[0]
                    self.passed_witnesses.add((rel, base_func))
            elif report.skipped:
                self._record_violation("skipped", self.skipped, report.nodeid)
            elif report.failed:
                self._record_violation("failed", self.failed, report.nodeid)
        elif report.when == "setup":
            if report.passed:
                if not is_subtest:
                    self.setup_passed.add(report.nodeid)
            elif report.skipped:
                self._record_violation("skipped", self.skipped, report.nodeid)
            elif report.failed:
                self._record_violation("failed", self.failed, report.nodeid)
        elif report.when == "teardown":
            if report.passed:
                if not is_subtest:
                    self.teardown_passed.add(report.nodeid)
            elif report.skipped:
                self._record_violation("skipped", self.skipped, report.nodeid)
            elif report.failed:
                self._record_violation("failed", self.failed, report.nodeid)


_REPO_SOURCE_SUBTREES = ("audits", "scripts", "campaigns", "site", "site_src", "protocol", ".github", ".git")
_FORBIDDEN_TRACKED_SEGMENTS = {
    ".venv",
    "__pycache__",
    "pyvenv.cfg",
    "sitecustomize",
    "sitecustomize.py",
    "usercustomize",
    "usercustomize.py",
}


def _forbidden_tracked_venv_files(repo_resolved: Path) -> list[str]:
    """Return any git-tracked venv, bytecode/compiled extension, pyvenv.cfg, *.pth, or sitecustomize/usercustomize path at any depth/casing."""
    bad: list[str] = []
    for tracked in _git_tracked_files(repo_resolved):
        parts = [seg.lower() for seg in tracked.split("/") if seg]
        if not parts:
            continue
        if any(seg in _FORBIDDEN_TRACKED_SEGMENTS for seg in parts) or parts[-1].endswith(FORBIDDEN_COMPILED_SUFFIXES):
            bad.append(tracked)
    return bad


def _is_same_or_under_icase(path: Path, root: Path) -> bool:
    """Case-insensitive path containment with exact segment boundary (handles macOS APFS & Linux)."""
    p_lc = path.as_posix().rstrip("/").lower()
    r_lc = root.as_posix().rstrip("/").lower()
    return p_lc == r_lc or p_lc.startswith(r_lc + "/")


def _rel_icase(path: Path, root: Path) -> str | None:
    p_lc = path.as_posix().rstrip("/").lower()
    r_lc = root.as_posix().rstrip("/").lower()
    if p_lc == r_lc:
        return ""
    if p_lc.startswith(r_lc + "/"):
        return p_lc[len(r_lc) + 1 :]
    return None


def _git_tracked_files(repo_resolved: Path, *pathspecs: str) -> list[str]:
    """Return any git-tracked paths matching pathspecs via NUL-delimited `git ls-files -z` (zero C-quoting)."""
    if not (repo_resolved / ".git").exists():
        return []
    cmd = ["git", "-C", str(repo_resolved), "ls-files", "-z"]
    if pathspecs:
        cmd.extend(["--", *pathspecs])
    clean_git_env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    proc = subprocess.run(cmd, env=clean_git_env, capture_output=True)
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"git ls-files -z check failed: {err}")
    raw = proc.stdout.decode("utf-8", errors="surrogateescape")
    return [entry for entry in raw.split("\0") if entry]


def _has_tracked_prefix_icase(repo_resolved: Path, rel_prefix_lc: str) -> bool:
    """Return True if any git-tracked path equals or lives under rel_prefix_lc (case-insensitively)."""
    norm = rel_prefix_lc.strip("/").lower()
    if not norm:
        return True
    for tracked in _git_tracked_files(repo_resolved):
        t_lc = tracked.lower()
        if t_lc == norm or t_lc.startswith(norm + "/"):
            return True
    return False


def _walk_posix_path(
    raw_path: Path,
    repo_resolved: Path,
    *,
    allowed_venv_root: Path | None = None,
) -> tuple[Path, bool, bool]:
    """
    Walk `raw_path` using physical POSIX namei() semantics (never collapsing `symlink/..`
    lexically) and return `(final_phys, touched_repo, has_bad_repo_symlink)`:
      - `has_bad_repo_symlink` is True if ANY symlink component resides strictly inside
        `repo_resolved` (its physical parent is at or under `repo_resolved`), while allowing
        symlinks strictly outside the repository (including `/tmp` or a symlinked repository
        root), standard Linux `<venv>/lib64 -> lib`, and Debian/Ubuntu
        `<venv>/local/{lib,bin,include} -> ../{lib,bin,include}` self-links inside a
        validated `allowed_venv_root`.
      - `touched_repo` is True if any intermediate physical directory lay strictly inside
        `repo_resolved` or the final physical path is at or under `repo_resolved`.
    """
    raw_str = str(raw_path)
    touched_repo = False
    if os.path.isabs(raw_str):
        cur_phys = Path("/")
        queue = [seg for seg in raw_str.split("/") if seg and seg != "."]
    else:
        cwd_env = os.environ.get("PWD")
        if cwd_env and os.path.isabs(cwd_env):
            _, _, cwd_bad = _walk_posix_path(
                Path(cwd_env), repo_resolved, allowed_venv_root=allowed_venv_root
            )
            if cwd_bad:
                return Path(cwd_env), True, True
        cur_phys = Path.cwd().resolve()
        queue = [seg for seg in raw_str.split("/") if seg and seg != "."]

    hops = 0
    while queue:
        if _rel_icase(cur_phys, repo_resolved):
            touched_repo = True
        seg = queue.pop(0)
        if not seg or seg == ".":
            continue
        if seg == "..":
            cur_phys = cur_phys.parent
            continue
        nxt = cur_phys / seg
        if _is_same_or_under_icase(cur_phys, repo_resolved) and nxt.is_symlink():
            if allowed_venv_root is not None and _rel_icase(cur_phys, allowed_venv_root) == "" and seg == "lib64":
                try:
                    t_lib64 = os.readlink(nxt)
                except OSError:
                    return nxt, True, True
                if t_lib64 not in {"lib", "./lib"}:
                    return nxt, True, True
            elif (
                allowed_venv_root is not None
                and _rel_icase(cur_phys, allowed_venv_root) == "local"
                and seg in {"lib", "bin", "include"}
            ):
                try:
                    t_local = os.readlink(nxt)
                except OSError:
                    return nxt, True, True
                if t_local != f"../{seg}":
                    return nxt, True, True
            else:
                return nxt, True, True
        if nxt.is_symlink():
            hops += 1
            if hops > 40:
                return nxt, touched_repo, True
            try:
                target = os.readlink(nxt)
            except OSError:
                return nxt, touched_repo, True
            t_segs = [s for s in target.split("/") if s and s != "."]
            if os.path.isabs(target):
                cur_phys = Path("/")
                queue = t_segs + queue
            else:
                queue = t_segs + queue
            continue
        cur_phys = nxt

    if _is_same_or_under_icase(cur_phys, repo_resolved):
        touched_repo = True
    return cur_phys, touched_repo, False


def _has_symlink_component_in_repo(
    raw_path: Path,
    repo_resolved: Path,
    *,
    allowed_venv_root: Path | None = None,
) -> bool:
    """Return True if `raw_path` traverses any forbidden symlink component inside `repo_resolved`."""
    return _walk_posix_path(raw_path, repo_resolved, allowed_venv_root=allowed_venv_root)[2]


def _is_in_ci() -> bool:
    return os.environ.get("CI") in {"true", "1"} or os.environ.get("GITHUB_ACTIONS") == "true"


def _check_venv_lib_tree(venv_root: Path) -> None:
    """Mirror run_all_audits.sh symlink guards for `<venv>/{lib,lib64,local}`."""
    lib_dir = venv_root / "lib"
    if lib_dir.is_symlink():
        raise RuntimeError(f"Refusing in-repo virtual environment with symlinked lib/: {lib_dir}")
    if lib_dir.is_dir():
        for child in sorted(lib_dir.iterdir()):
            if child.is_symlink():
                raise RuntimeError(f"Refusing in-repo virtual environment with symlinked lib component: {child}")
            if child.is_dir():
                for grand in sorted(child.iterdir()):
                    if grand.is_symlink():
                        raise RuntimeError(
                            f"Refusing in-repo virtual environment with symlinked site-packages component: {grand}"
                        )

    lib64_dir = venv_root / "lib64"
    if lib64_dir.is_symlink():
        try:
            t_lib64 = os.readlink(lib64_dir)
        except OSError as exc:
            raise RuntimeError(f"Failed to readlink {lib64_dir}: {exc}") from exc
        if t_lib64 not in {"lib", "./lib"}:
            raise RuntimeError(
                f"Refusing in-repo virtual environment with untrusted lib64 symlink: {lib64_dir} -> {t_lib64}"
            )
    elif lib64_dir.is_dir():
        for child in sorted(lib64_dir.iterdir()):
            if child.is_symlink():
                raise RuntimeError(f"Refusing in-repo virtual environment with symlinked lib64 component: {child}")
            if child.is_dir():
                for grand in sorted(child.iterdir()):
                    if grand.is_symlink():
                        raise RuntimeError(
                            f"Refusing in-repo virtual environment with symlinked lib64 site-packages component: {grand}"
                        )

    inc_dir = venv_root / "include"
    if inc_dir.is_symlink():
        raise RuntimeError(f"Refusing in-repo virtual environment with symlinked include/: {inc_dir}")

    local_dir = venv_root / "local"
    if local_dir.is_symlink():
        raise RuntimeError(f"Refusing in-repo virtual environment with symlinked local/: {local_dir}")
    if local_dir.is_dir():
        for depth1 in sorted(local_dir.iterdir()):
            if depth1.is_symlink():
                try:
                    t_local = os.readlink(depth1)
                except OSError as exc:
                    raise RuntimeError(f"Failed to readlink {depth1}: {exc}") from exc
                if depth1.name in {"lib", "bin", "include"} and t_local == f"../{depth1.name}":
                    continue
                raise RuntimeError(
                    f"Refusing in-repo virtual environment with untrusted local/ symlink: {depth1} -> {t_local}"
                )
            if depth1.is_dir():
                for depth2 in sorted(depth1.iterdir()):
                    if depth2.is_symlink():
                        raise RuntimeError(
                            f"Refusing in-repo virtual environment with symlink inside local/: {depth2}"
                        )
                    if depth2.is_dir():
                        for depth3 in sorted(depth2.iterdir()):
                            if depth3.is_symlink():
                                raise RuntimeError(
                                    f"Refusing in-repo virtual environment with symlink inside local/: {depth3}"
                                )


def _resolve_and_validate_in_repo_venv(repo_resolved: Path) -> Path | None:
    """
    Validate `sys.prefix`, `sys.exec_prefix`, `sys.base_prefix`, and `sys.base_exec_prefix`
    and fail closed on any CI in-repo environment, symlink traversal, tracked venv, or
    untrusted in-repo prefix. Returns the validated in-repo venv root (local only) or None.
    """
    in_ci = _is_in_ci()
    forbidden_subtrees = [(repo_resolved / sub).resolve() for sub in _REPO_SOURCE_SUBTREES]

    # Base prefixes must never live inside or traverse through the repository.
    for label, raw_base in (
        ("sys.base_prefix", getattr(sys, "base_prefix", "")),
        ("sys.base_exec_prefix", getattr(sys, "base_exec_prefix", "")),
    ):
        if not raw_base:
            continue
        base_phys, base_touched, base_bad_sym = _walk_posix_path(Path(raw_base), repo_resolved)
        if base_bad_sym or base_touched or _is_same_or_under_icase(base_phys, repo_resolved):
            raise RuntimeError(f"Refusing Python interpreter with in-repo {label}: {raw_base}")

    validated_venv: Path | None = None
    for label, raw_val in (("sys.prefix", sys.prefix), ("sys.exec_prefix", sys.exec_prefix)):
        if not raw_val:
            raise RuntimeError(f"Empty {label} in Layer 1 pytest runner")
        pref_phys, touched, bad_sym = _walk_posix_path(Path(raw_val), repo_resolved)
        if bad_sym:
            raise RuntimeError(f"Refusing {label} containing an in-repo symlink component: {raw_val}")
        if not _is_same_or_under_icase(pref_phys, repo_resolved):
            if touched:
                raise RuntimeError(f"Refusing {label} traversing through repository: {raw_val}")
            continue
        if in_ci:
            raise RuntimeError(f"Refusing in-repo Python virtual environment in CI ({label}): {pref_phys}")
        rel_prefix_lc = _rel_icase(pref_phys, repo_resolved)
        if not rel_prefix_lc:
            raise RuntimeError(f"Refusing {label} equal to repository root: {pref_phys}")
        if any(_is_same_or_under_icase(pref_phys, f) for f in forbidden_subtrees):
            raise RuntimeError(f"Refusing {label} inside forbidden repository subtree: {pref_phys}")
        pyvenv_cfg = pref_phys / "pyvenv.cfg"
        if not pyvenv_cfg.is_file() or pyvenv_cfg.is_symlink():
            raise RuntimeError(f"Refusing in-repo {label} with missing or symlinked pyvenv.cfg: {pref_phys}")
        bin_dir = pref_phys / "bin"
        if bin_dir.is_symlink() or not bin_dir.is_dir():
            raise RuntimeError(f"Refusing in-repo {label} with missing or symlinked bin/ directory: {pref_phys}")
        if _has_tracked_prefix_icase(repo_resolved, rel_prefix_lc):
            raise RuntimeError(f"Refusing git-tracked in-repo virtual environment ({label}): {rel_prefix_lc}")
        _check_venv_lib_tree(pref_phys)
        if validated_venv is not None and _rel_icase(pref_phys, validated_venv) != "":
            raise RuntimeError(f"Refusing mismatched in-repo sys.prefix ({validated_venv}) vs {label} ({pref_phys})")
        validated_venv = pref_phys
    return validated_venv


def _get_os_self_executable() -> Path | None:
    """Return the kernel-verified real path of the currently executing process binary."""
    if sys.platform.startswith("linux"):
        proc_exe = Path("/proc/self/exe")
        if proc_exe.exists():
            return proc_exe.resolve()
        return None
    if sys.platform == "darwin":
        libc = ctypes.CDLL(None)
        fn = libc._NSGetExecutablePath
        fn.argtypes = [ctypes.c_char_p, ctypes.POINTER(ctypes.c_uint32)]
        fn.restype = ctypes.c_int
        size = ctypes.c_uint32(4096)
        buf = ctypes.create_string_buffer(size.value)
        rc = fn(buf, ctypes.byref(size))
        if rc != 0:
            buf = ctypes.create_string_buffer(size.value + 1)
            rc = fn(buf, ctypes.byref(size))
            if rc != 0:
                return None
        raw = os.fsdecode(buf.value)
        return Path(raw).resolve() if raw else None
    return None


def _verify_real_process_executable(final_exe: Path, prefix_resolved: Path) -> None:
    """Verify `final_exe` is a real binary matching the running Python process (blocking forged `sys.executable`)."""
    if not final_exe.is_file() or not os.access(final_exe, os.X_OK):
        raise RuntimeError(f"Refusing missing or non-executable sys.executable target: {final_exe}")
    try:
        with final_exe.open("rb") as fh:
            head = fh.read(2)
    except OSError as exc:
        raise RuntimeError(f"Failed to inspect sys.executable target {final_exe}: {exc}") from exc
    if head == b"#!":
        raise RuntimeError(f"Refusing script-backed sys.executable target: {final_exe}")

    real_self = _get_os_self_executable()
    if real_self is None:
        if sys.platform == "darwin" or sys.platform.startswith("linux"):
            raise RuntimeError("Failed to determine OS-verified executable path for current Python process")
        return

    is_macos_framework_app = (
        sys.platform == "darwin"
        and len(real_self.parts) >= 8
        and real_self.parts[-5:] == ("Resources", "Python.app", "Contents", "MacOS", "Python")
        and real_self.parents[5].name == "Versions"
        and real_self.parents[6].name.endswith(".framework")
    )

    # On macOS (darwin), CPython honors __PYVENV_LAUNCHER__ during startup to override both
    # sys.executable and sys.prefix and then unsets __PYVENV_LAUNCHER__ from os.environ before
    # user code executes. For non-Framework interpreters, sys.orig_argv[0] MUST match
    # sys.executable (same parent directory and basename without dereferencing the venv symlink).
    if sys.platform == "darwin" and not is_macos_framework_app:
        orig_argv = getattr(sys, "orig_argv", None)
        if not orig_argv or not orig_argv[0]:
            raise RuntimeError("Missing sys.orig_argv[0] while validating macOS Python launcher")
        orig0 = orig_argv[0]
        resolved_orig = orig0 if os.sep in orig0 else shutil.which(orig0)
        if not resolved_orig:
            raise RuntimeError(f"Unable to locate invoked Python launcher {orig0!r} to verify against sys.executable")
        orig_path = Path(resolved_orig)
        exe_path = Path(sys.executable)
        try:
            same_launcher_dir = os.path.samefile(orig_path.parent, exe_path.parent)
        except OSError as exc:
            raise RuntimeError(
                f"Failed to verify macOS Python launcher directory ({orig_path} vs {exe_path}): {exc}"
            ) from exc
        if not same_launcher_dir or orig_path.name != exe_path.name:
            raise RuntimeError(
                f"Refusing launcher-overridden Python environment (__PYVENV_LAUNCHER__ / argv0 mismatch): "
                f"invoked {orig_path} but sys.executable is {exe_path}"
            )

    try:
        if os.path.samefile(final_exe, real_self):
            return
    except OSError as exc:
        raise RuntimeError(f"Failed to compare sys.executable ({final_exe}) with running process ({real_self}): {exc}") from exc

    # macOS Framework Python launchers (`<...>.framework/Versions/X.Y/bin/python*` or venv `--copies`
    # copies thereof) re-exec `<...>.framework/Versions/X.Y/Resources/Python.app/Contents/MacOS/Python`.
    if is_macos_framework_app:
        fw_bin = real_self.parents[4] / "bin"
        if fw_bin.is_dir():
            try:
                if final_exe.name.startswith("python") and os.path.samefile(final_exe.parent, fw_bin):
                    return
            except OSError:
                pass
            pyvenv_cfg = prefix_resolved / "pyvenv.cfg"
            pref_bin = prefix_resolved / "bin"
            if (
                pyvenv_cfg.is_file()
                and not pyvenv_cfg.is_symlink()
                and pref_bin.is_dir()
                and os.path.samefile(final_exe.parent, pref_bin)
            ):
                final_sha = hashlib.sha256(final_exe.read_bytes()).hexdigest()
                for cand in sorted(fw_bin.iterdir()):
                    if (
                        not cand.name.startswith("python")
                        or cand.is_symlink()
                        or not cand.is_file()
                        or not os.access(cand, os.X_OK)
                    ):
                        continue
                    if hashlib.sha256(cand.read_bytes()).hexdigest() == final_sha:
                        return

    raise RuntimeError(
        f"Refusing forged sys.executable ({sys.executable!r} -> {final_exe}) "
        f"that does not match running Python binary ({real_self})"
    )


def _validate_interpreter_executable(repo_resolved: Path, allowed_venv_root: Path | None) -> None:
    """
    Validate `sys.executable` hop-by-hop using POSIX namei() semantics (mirroring
    `run_all_audits.sh`) and verify the resolved binary matches the running Python process.
    """
    raw_exe = sys.executable
    if not raw_exe:
        raise RuntimeError("Empty sys.executable in Layer 1 pytest runner")
    in_ci = _is_in_ci()
    allowed_bin = (allowed_venv_root / "bin").resolve() if allowed_venv_root is not None else None

    cur_exe = Path(raw_exe)
    final_exe: Path | None = None
    for _ in range(40):
        cur_dir_phys, touched_repo, bad_sym = _walk_posix_path(
            cur_exe.parent, repo_resolved, allowed_venv_root=allowed_venv_root
        )
        if bad_sym:
            raise RuntimeError(f"Refusing sys.executable traversing an in-repo symlink: {raw_exe} (hop: {cur_exe})")
        if touched_repo or _is_same_or_under_icase(cur_dir_phys, repo_resolved):
            if in_ci:
                raise RuntimeError(f"Refusing in-repo Python executable in CI: {raw_exe} (hop: {cur_exe})")
            if allowed_bin is None or _rel_icase(cur_dir_phys, allowed_bin) != "":
                raise RuntimeError(
                    f"Refusing Python executable outside validated <venv>/bin/: {raw_exe} (hop: {cur_exe})"
                )
        cur_norm = cur_dir_phys / cur_exe.name
        if not cur_norm.is_symlink():
            final_exe = cur_norm
            break
        try:
            link_target = os.readlink(cur_norm)
        except OSError as exc:
            raise RuntimeError(f"Failed to readlink sys.executable hop {cur_norm}: {exc}") from exc
        if not link_target:
            raise RuntimeError(f"Empty symlink target for sys.executable hop {cur_norm}")
        cur_exe = Path(link_target) if os.path.isabs(link_target) else (cur_dir_phys / link_target)

    if final_exe is None:
        raise RuntimeError(f"Refusing sys.executable with symlink loop (>40 hops): {raw_exe}")

    _verify_real_process_executable(final_exe, Path(sys.prefix).resolve())


_WORKER_FORBIDDEN_ENV = (
    "PYTHONPATH",
    "PYTHONSTARTUP",
    "PYTHONUSERBASE",
    "PYTHONHOME",
    "PYTHONPLATLIBDIR",
    "PYTHONINSPECT",
    "PYTHONPYCACHEPREFIX",
    "PYTHONOPTIMIZE",
    "PYTHONBREAKPOINT",
    "PYTHON_FROZEN_MODULES",
    "PYTHONPROFILEIMPORTTIME",
    "PYTHONEXECUTABLE",
    "__PYVENV_LAUNCHER__",
    "PYTHONWARNINGS",
    "PYTHONHASHSEED",
    "PYTHONINTMAXSTRDIGITS",
    "PYTHONCASEOK",
    "PYTEST_ADDOPTS",
    "PYTEST_PLUGINS",
)


def _venv_includes_system_site_packages(prefix_resolved: Path) -> bool:
    pyvenv_cfg = prefix_resolved / "pyvenv.cfg"
    if not pyvenv_cfg.is_file() or pyvenv_cfg.is_symlink():
        return False
    try:
        for line in pyvenv_cfg.read_text(encoding="utf-8", errors="replace").splitlines():
            key, sep, val = line.partition("=")
            if sep and key.strip().lower() == "include-system-site-packages":
                return val.strip().lower() == "true"
    except OSError:
        return False
    return False


def _trusted_interpreter_dirs(repo_resolved: Path, allowed_venv_root: Path | None = None) -> list[Path]:
    """
    Return the active Python interpreter's own stdlib / site-packages directories (excluding
    `PYTHONUSERBASE` / user site-packages) so a genuine untracked repo-local virtual environment
    (such as `.venv` created locally by README / join.txt) works cleanly while strictly excluding:
      - any in-repo virtual environment in CI (`CI=true`/`CI=1`/`GITHUB_ACTIONS=true`),
      - any git-tracked (case-insensitively) or symlinked `pyvenv.cfg` / venv directory inside the repo,
      - the repository root and all source/audit/config subtrees (case-insensitively).
    """
    forbidden_subtrees = [(repo_resolved / sub).resolve() for sub in _REPO_SOURCE_SUBTREES]
    if allowed_venv_root is None:
        allowed_venv_root = _resolve_and_validate_in_repo_venv(repo_resolved)
    in_repo_venv = allowed_venv_root is not None
    prefix_resolved = allowed_venv_root if in_repo_venv else Path(sys.prefix).resolve()

    candidates: list[str] = []
    sc_paths = sysconfig.get_paths()
    for key in ("stdlib", "platstdlib", "purelib", "platlib"):
        val = sc_paths.get(key)
        if val:
            candidates.append(val)
    if hasattr(site, "getsitepackages"):
        candidates.extend(site.getsitepackages())
        if _venv_includes_system_site_packages(prefix_resolved):
            base_prefixes = [p for p in (getattr(sys, "base_prefix", ""), getattr(sys, "base_exec_prefix", "")) if p]
            if base_prefixes:
                candidates.extend(site.getsitepackages(base_prefixes))

    trusted: list[Path] = []
    seen: set[Path] = set()
    for raw in candidates:
        if not raw:
            continue
        if _has_symlink_component_in_repo(Path(raw), repo_resolved, allowed_venv_root=allowed_venv_root):
            raise RuntimeError(f"Refusing interpreter path containing an in-repo symlink component: {raw}")
        try:
            p = Path(raw).resolve()
        except OSError:
            continue
        if p in seen or not p.is_dir():
            continue
        if _rel_icase(p, repo_resolved) == "" or any(_is_same_or_under_icase(p, f) for f in forbidden_subtrees):
            continue
        if _is_same_or_under_icase(p, repo_resolved):
            if not (in_repo_venv and _rel_icase(p, prefix_resolved)):
                continue
        seen.add(p)
        trusted.append(p)
    return trusted


def _path_in_any_root(path: Path, roots: list[Path]) -> bool:
    return any(_is_same_or_under_icase(path, root) for root in roots)


def _validate_sys_path_no_repo_symlinks(repo_resolved: Path, allowed_venv_root: Path | None) -> None:
    """Fail closed if any active sys.path entry traverses a symlink component residing inside the repo."""
    for entry in sys.path:
        if not entry:
            continue
        if _has_symlink_component_in_repo(Path(entry), repo_resolved, allowed_venv_root=allowed_venv_root):
            raise RuntimeError(f"Refusing sys.path entry containing an in-repo symlink component: {entry}")


def _validate_runtime_environment(repo_resolved: Path, *, strict_worker: bool = False) -> tuple[Path | None, list[Path]]:
    """Fail-closed startup checks shared by both main() and isolated --suite-worker subprocesses."""
    if sys.flags.optimize != 0:
        raise RuntimeError("Refusing to execute Layer 1 pytest witness gate under Python optimize mode (-O / PYTHONOPTIMIZE)")
    if sys.pycache_prefix is not None:
        raise RuntimeError(f"Refusing to execute Layer 1 pytest witness gate with PYTHONPYCACHEPREFIX set: {sys.pycache_prefix!r}")
    if strict_worker:
        if sys.flags.dont_write_bytecode == 0:
            raise RuntimeError(
                "Refusing to execute Layer 1 --suite-worker without -B or PYTHONDONTWRITEBYTECODE=1"
            )
        if sys.flags.no_user_site == 0 and getattr(site, "ENABLE_USER_SITE", False):
            raise RuntimeError(
                "Refusing to execute Layer 1 --suite-worker with active user site-packages "
                "(set PYTHONNOUSERSITE=1 or pass -s)"
            )
    forbidden_vars = _WORKER_FORBIDDEN_ENV if strict_worker else ("PYTHONEXECUTABLE", "__PYVENV_LAUNCHER__")
    for env_var in forbidden_vars:
        if os.environ.get(env_var):
            raise RuntimeError(f"Refusing to execute Layer 1 pytest witness gate with {env_var} set: {os.environ.get(env_var)!r}")
    allowed_venv_root = _resolve_and_validate_in_repo_venv(repo_resolved)
    _validate_interpreter_executable(repo_resolved, allowed_venv_root)
    _validate_sys_path_no_repo_symlinks(repo_resolved, allowed_venv_root)
    trusted_dirs = _trusted_interpreter_dirs(repo_resolved, allowed_venv_root=allowed_venv_root)
    return allowed_venv_root, trusted_dirs


def _run_suite_worker(repo_root: Path, suite_dir: Path, report_dest: str, test_files: list[Path]) -> int:
    # Capture private references, drain & close the one-shot HMAC nonce pipe (never passed via
    # process envp or argv), scrub sys.argv, and duplicate any inherited report pipe FD BEFORE
    # importing pytest or any test code.
    _json_dumps = json.dumps
    _hmac_new = hmac.new
    _sha256 = hashlib.sha256
    _os_read = os.read
    _os_write = os.write
    _os_close = os.close

    env_nonce = os.environ.pop("_SQG_REPORT_NONCE", None)
    sys.argv[:] = ["pytest"]
    sys.dont_write_bytecode = True

    private_fd: int | None = None
    report_path: Path | None = None
    nonce_bytes: bytes | None = None
    if report_dest.startswith("fd:"):
        parts = report_dest.split(":")
        if len(parts) != 3:
            raise RuntimeError(f"Invalid pipe descriptor destination (expected fd:<report_fd>:<nonce_fd>): {report_dest!r}")
        try:
            orig_fd = int(parts[1])
            nonce_fd = int(parts[2])
        except ValueError as exc:
            raise RuntimeError(f"Invalid pipe descriptor destination: {report_dest!r}") from exc
        if orig_fd <= 2 or nonce_fd <= 2 or orig_fd == nonce_fd:
            raise RuntimeError(f"Refusing stdio or duplicate descriptor for report/nonce pipes: {orig_fd}, {nonce_fd}")
        try:
            chunks: list[bytes] = []
            while True:
                chunk = _os_read(nonce_fd, 256)
                if not chunk:
                    break
                chunks.append(chunk)
                if sum(len(c) for c in chunks) > 1024:
                    raise RuntimeError("Oversized payload on HMAC nonce pipe")
        finally:
            try:
                _os_close(nonce_fd)
            except OSError:
                pass
        raw_nonce = b"".join(chunks).strip()
        if len(raw_nonce) != 64:
            raise RuntimeError("Missing or invalid HMAC nonce on one-shot nonce pipe")
        nonce_bytes = raw_nonce
        del chunks, raw_nonce
        private_fd = os.dup(orig_fd)
        os.set_inheritable(private_fd, False)
        _os_close(orig_fd)
    else:
        report_path = Path(report_dest).resolve()
        if env_nonce:
            nonce_bytes = env_nonce.encode("ascii")
    del env_nonce

    recorded_violations: list[dict[str, object]] = []

    def _emit_pipe_record(record: dict[str, object]) -> None:
        if record.get("kind") == "event":
            recorded_violations.append(record)
        if private_fd is None or nonce_bytes is None:
            return
        canonical = _json_dumps(record, sort_keys=True, separators=(",", ":")).encode("utf-8")
        sig = _hmac_new(nonce_bytes, canonical, _sha256).hexdigest()
        line = (_json_dumps({"data": record, "hmac": sig}, separators=(",", ":")) + "\n").encode("utf-8")
        view = memoryview(line)
        written = 0
        while written < len(view):
            n = _os_write(private_fd, view[written:])
            if n <= 0:
                raise OSError("Short/closed write to authenticated report pipe")
            written += n

    try:
        # Enforce strict environment & sys.path isolation BEFORE importing pytest even when
        # `--suite-worker` is invoked directly, so neither repo files nor PYTHONPATH /
        # PYTHONUSERBASE / third-party plugin autoloading can shadow or hijack the test framework.
        repo_resolved = repo_root.resolve()
        _, trusted_dirs = _validate_runtime_environment(repo_resolved, strict_worker=True)
        audits_dir = repo_resolved / "audits"
        if audits_dir.is_symlink() or not audits_dir.is_dir():
            raise RuntimeError(f"Missing or symlinked audits/ directory under {repo_resolved}")
        audits_resolved = audits_dir.resolve()
        suite_phys, _, suite_bad_sym = _walk_posix_path(suite_dir, repo_resolved)
        if suite_bad_sym or not suite_phys.is_dir() or suite_phys.parent != audits_resolved:
            raise RuntimeError(
                f"Refusing suite_dir outside direct audits/<suite>/ directory or via in-repo symlink: {suite_dir}"
            )
        for dirpath, dirnames, filenames in os.walk(suite_phys, followlinks=False):
            dp = Path(dirpath)
            next_dirs: list[str] = []
            for d in sorted(dirnames):
                full_d = dp / d
                if full_d.is_symlink():
                    raise RuntimeError(f"Forbidden symlink directory inside suite: {full_d.relative_to(repo_resolved).as_posix()}")
                d_lc = d.lower()
                if d_lc in FORBIDDEN_PYTEST_DIRS or _is_shadowing_module_name(d):
                    raise RuntimeError(f"Forbidden or stdlib-shadowing directory inside suite: {full_d.relative_to(repo_resolved).as_posix()}")
                if d_lc == ".lake":
                    if d != ".lake" or not (dp / "lakefile.toml").is_file():
                        raise RuntimeError(f"Forbidden .lake directory outside Lean package: {full_d.relative_to(repo_resolved).as_posix()}")
                    continue
                next_dirs.append(d)
            dirnames[:] = next_dirs
            for fn in sorted(filenames):
                full_f = dp / fn
                if full_f.is_symlink():
                    raise RuntimeError(f"Forbidden symlink file inside suite: {full_f.relative_to(repo_resolved).as_posix()}")
                fn_lc = fn.lower()
                if fn_lc.endswith(".py") and not fn.endswith(".py"):
                    raise RuntimeError(f"Forbidden non-lowercase .py extension inside suite: {full_f.relative_to(repo_resolved).as_posix()}")
                if fn_lc.endswith("_test.py") or fn_lc == "test.py" or (
                    fn_lc.endswith(".py") and fn_lc.startswith("test_") and not fn.startswith("test_")
                ):
                    raise RuntimeError(
                        f"Forbidden non-canonical test filename inside suite (use lowercase test_*.py): "
                        f"{full_f.relative_to(repo_resolved).as_posix()}"
                    )
                if fn_lc in FORBIDDEN_PYTEST_FILES or fn_lc.endswith(FORBIDDEN_COMPILED_SUFFIXES):
                    raise RuntimeError(f"Forbidden pytest/config/bytecode/extension file inside suite: {full_f.relative_to(repo_resolved).as_posix()}")
                if fn.endswith(".py"):
                    if _is_shadowing_module_name(full_f.stem):
                        raise RuntimeError(
                            f"Forbidden stdlib/framework-shadowing Python module inside suite: {full_f.relative_to(repo_resolved).as_posix()}"
                        )
                    ast_err = _check_audit_python_ast(full_f, repo_resolved)
                    if ast_err:
                        raise RuntimeError(ast_err)
        if not test_files:
            raise RuntimeError("No test_files supplied to --suite-worker")
        validated_test_files: list[Path] = []
        for raw_tf in test_files:
            tf_phys, _, tf_bad_sym = _walk_posix_path(raw_tf, repo_resolved)
            if tf_bad_sym or not tf_phys.is_file() or not tf_phys.is_relative_to(suite_phys):
                raise RuntimeError(f"Refusing test file outside suite_dir or via in-repo symlink: {raw_tf}")
            if not (tf_phys.name.startswith("test_") and tf_phys.name.endswith(".py")):
                raise RuntimeError(f"Refusing non-test_*.py file in --suite-worker: {raw_tf}")
            ast_err = _check_audit_python_ast(tf_phys, repo_resolved)
            if ast_err:
                raise RuntimeError(ast_err)
            validated_test_files.append(tf_phys)
        for bad_env in _WORKER_FORBIDDEN_ENV:
            os.environ.pop(bad_env, None)
        os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
        os.environ["PYTHONNOUSERSITE"] = "1"
        os.environ["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
        forbidden_subtrees = [(repo_resolved / sub).resolve() for sub in _REPO_SOURCE_SUBTREES]

        filtered_path: list[str] = []
        for entry in sys.path:
            if not entry:
                continue
            try:
                ep = Path(entry).resolve()
            except OSError:
                continue
            if not _path_in_any_root(ep, trusted_dirs):
                continue
            filtered_path.append(entry)
        sys.path[:] = filtered_path

        import _pytest
        import pluggy
        import pytest

        allowed_roots: list[Path] = []
        for mod in (pytest, _pytest, pluggy):
            mf = getattr(mod, "__file__", None)
            if not mf:
                raise RuntimeError(f"Installed test framework module {mod.__name__} missing __file__")
            mp = Path(mf).resolve()
            if any(_is_same_or_under_icase(mp, f) for f in forbidden_subtrees):
                raise RuntimeError(f"Refusing to execute shadowed {mod.__name__} inside repo source tree: {mp}")
            if not _path_in_any_root(mp, trusted_dirs):
                raise RuntimeError(f"Refusing to execute {mod.__name__} outside trusted interpreter directories: {mp}")
            allowed_roots.append(mp.parent)

        # Append suite_dir AFTER stdlib & site-packages so suite helpers import cleanly without shadowing frameworks
        suite_str = str(suite_phys)
        if suite_str not in sys.path:
            sys.path.append(suite_str)

        # Mark pytest_sessionstart trylast so built-in fixtures/session plugins register first,
        # while freezing strictly BEFORE any test file is imported or collected.
        # Mark pytest_pyfunc_call tryfirst so non-None returns are rejected before warnings filters.
        StrictWitnessRecorder.pytest_sessionstart = pytest.hookimpl(trylast=True)(StrictWitnessRecorder.pytest_sessionstart)
        StrictWitnessRecorder.pytest_pyfunc_call = pytest.hookimpl(tryfirst=True)(StrictWitnessRecorder.pytest_pyfunc_call)
        worker_pyfunc_passed: set[str] = set()

        def _record_pyfunc_passed(nodeid: str) -> None:
            worker_pyfunc_passed.add(nodeid)
            if private_fd is not None:
                _emit_pipe_record({"kind": "pyfunc_passed", "nodeid": nodeid})

        recorder = StrictWitnessRecorder(
            repo_resolved,
            allowed_roots,
            emit_event=_emit_pipe_record,
            on_pyfunc_pass=_record_pyfunc_passed,
        )
        rc = 1
        try:
            rc = int(
                pytest.main(
                    [
                        "-q",
                        "-p",
                        "no:cacheprovider",
                        "-p",
                        "no:debugging",
                        "--noconftest",
                        "--import-mode=append",
                        "--rootdir",
                        str(repo_resolved),
                        "-o",
                        "addopts=",
                        "-o",
                        "python_files=test_*.py",
                        "-o",
                        "python_classes=",
                        "-o",
                        "python_functions=test_*",
                        "-c",
                        os.devnull,
                        "--strict-markers",
                        "-W",
                        "error::pytest.PytestCollectionWarning",
                        "-W",
                        "error::pytest.PytestReturnNotNoneWarning",
                        *[str(tf) for tf in validated_test_files],
                    ],
                    plugins=[recorder],
                )
            )
        finally:
            payload: dict[str, object] = {
                "rc": rc,
                "collected_nodeids": recorder.collected_nodeids,
                "collected_files": recorder.collected_files,
                "collected_symbols": sorted([list(k) for k in recorder.collected_symbols]),
                "setup_passed": sorted(recorder.setup_passed),
                "call_passed": sorted(recorder.call_passed),
                "pyfunc_passed": sorted(worker_pyfunc_passed),
                "teardown_passed": sorted(recorder.teardown_passed),
                "passed_nodeids": recorder.passed_nodeids,
                "passed_witnesses": sorted([list(k) for k in recorder.passed_witnesses]),
                "collect_skipped": recorder.collect_skipped,
                "collect_failed": recorder.collect_failed,
                "deselected": recorder.deselected,
                "skipped": recorder.skipped,
                "xfailed": recorder.xfailed,
                "failed": recorder.failed,
                "forbidden_plugins": sorted(set(recorder.forbidden_plugins)),
                "skipped_plugins": sorted(set(recorder.skipped_plugins)),
                "streamed_violations": list(recorded_violations),
                "session_finished": recorder.session_finished,
                "session_exitstatus": recorder.session_exitstatus,
                "session_shouldstop": recorder.session_shouldstop,
            }
            if private_fd is not None:
                _emit_pipe_record({"kind": "final", "payload": payload})
            elif report_path is not None:
                report_path.write_text(_json_dumps(payload), encoding="utf-8", newline="\n")
        collected_set = set(recorder.collected_nodeids)
        missing_file_cases = any(
            recorder.collected_files.get(tf.relative_to(repo_resolved).as_posix(), 0) < 1
            for tf in validated_test_files
        )
        ast_parity_errors = _verify_ast_collection_parity(
            validated_test_files, repo_resolved, recorder.collected_symbols
        )
        if (
            not recorder.collected_nodeids
            or missing_file_cases
            or ast_parity_errors
            or recorded_violations
            or len(recorder.passed_nodeids) != len(recorder.collected_nodeids)
            or len(collected_set) != len(recorder.collected_nodeids)
            or recorder.setup_passed != collected_set
            or recorder.call_passed != collected_set
            or worker_pyfunc_passed != collected_set
            or recorder.teardown_passed != collected_set
            or recorder.forbidden_plugins
            or recorder.skipped_plugins
            or recorder.collect_skipped
            or recorder.collect_failed
            or recorder.deselected
            or recorder.skipped
            or recorder.xfailed
            or recorder.failed
            or recorder.session_finished is not True
            or recorder.session_exitstatus != 0
            or recorder.session_shouldstop
        ):
            return rc or 1
        return rc
    finally:
        if private_fd is not None:
            try:
                _os_close(private_fd)
            except OSError:
                pass


_RESERVED_MODULE_NAMES_LC = frozenset(
    {
        *(n.lower() for n in getattr(sys, "stdlib_module_names", ())),
        *(n.lower() for n in sys.builtin_module_names),
        "pytest",
        "_pytest",
        "pluggy",
        "numpy",
        "scipy",
        "sympy",
        "mpmath",
        "run_pytest_witnesses",
    }
)


def _is_shadowing_module_name(stem: str) -> bool:
    """Return True if a suite-local `.py` stem or directory shadows Python stdlib/builtins or core frameworks."""
    return stem.lower() in _RESERVED_MODULE_NAMES_LC


def _has_fixture_decorator(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    for dec in node.decorator_list:
        target = dec.func if isinstance(dec, ast.Call) else dec
        if isinstance(target, ast.Name) and target.id == "fixture":
            return True
        if isinstance(target, ast.Attribute) and target.attr == "fixture":
            return True
    return False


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


def _is_test_symbol_name(name: str) -> bool:
    return name == "__test__" or name.startswith("test_") or name.startswith("Test") or name == "runTest"


def _is_noncanonical_test_fn_name(name: str) -> bool:
    return (name.startswith("test") and not name.startswith("test_")) or name == "runTest"


_UNITTEST_BASE_NAMES = frozenset({"TestCase", "IsolatedAsyncioTestCase"})


def _expr_references_any(expr: ast.expr, names: set[str] | frozenset[str]) -> bool:
    for sub in ast.walk(expr):
        if isinstance(sub, ast.Name) and sub.id in names:
            return True
        if isinstance(sub, ast.Attribute) and sub.attr in names:
            return True
    return False


def _collect_testcase_aliases(tree: ast.AST) -> set[str]:
    """Fixpoint collection of local aliases and subclasses of unittest.TestCase / IsolatedAsyncioTestCase."""
    aliases: set[str] = set(_UNITTEST_BASE_NAMES)
    changed = True
    while changed:
        changed = False
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    if alias.name in aliases:
                        bound = alias.asname or alias.name
                        if bound not in aliases:
                            aliases.add(bound)
                            changed = True
            elif isinstance(node, ast.Assign):
                if _expr_references_any(node.value, aliases):
                    for tgt in node.targets:
                        for sub in ast.walk(tgt):
                            if isinstance(sub, ast.Name) and sub.id not in aliases:
                                aliases.add(sub.id)
                                changed = True
            elif isinstance(node, ast.AnnAssign):
                if node.value is not None and _expr_references_any(node.value, aliases):
                    if isinstance(node.target, ast.Name) and node.target.id not in aliases:
                        aliases.add(node.target.id)
                        changed = True
            elif isinstance(node, ast.ClassDef):
                if any(_expr_references_any(b, aliases) for b in node.bases):
                    if node.name not in aliases:
                        aliases.add(node.name)
                        changed = True
    return aliases


def _attr_root_name(node: ast.AST) -> str | None:
    cur: ast.AST = node
    while isinstance(cur, (ast.Attribute, ast.Subscript)):
        cur = cur.value
    return cur.id if isinstance(cur, ast.Name) else None


def _collect_symbol_aliases(tree: ast.AST, seed_names: set[str], *, import_module: str | None = None) -> set[str]:
    """Fixpoint collection of local variables/aliases derived from `seed_names` (and optional module import)."""
    aliases: set[str] = set(seed_names)
    if import_module is not None:
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == import_module:
                        aliases.add(alias.asname or alias.name)
    changed = True
    while changed:
        changed = False
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                if _expr_references_any(node.value, aliases):
                    for tgt in node.targets:
                        for sub in ast.walk(tgt):
                            if isinstance(sub, ast.Name) and sub.id not in aliases:
                                aliases.add(sub.id)
                                changed = True
            elif isinstance(node, ast.AnnAssign):
                if node.value is not None and _expr_references_any(node.value, aliases):
                    if isinstance(node.target, ast.Name) and node.target.id not in aliases:
                        aliases.add(node.target.id)
                        changed = True
            elif isinstance(node, ast.NamedExpr):
                if _expr_references_any(node.value, aliases) and node.target.id not in aliases:
                    aliases.add(node.target.id)
                    changed = True
            elif isinstance(node, (ast.For, ast.AsyncFor)):
                if _expr_references_any(node.iter, aliases):
                    for sub in ast.walk(node.target):
                        if isinstance(sub, ast.Name) and sub.id not in aliases:
                            aliases.add(sub.id)
                            changed = True
            elif isinstance(node, (ast.With, ast.AsyncWith)):
                for witem in node.items:
                    if witem.optional_vars is not None and _expr_references_any(witem.context_expr, aliases):
                        for sub in ast.walk(witem.optional_vars):
                            if isinstance(sub, ast.Name) and sub.id not in aliases:
                                aliases.add(sub.id)
                                changed = True
            elif isinstance(node, ast.comprehension):
                if _expr_references_any(node.iter, aliases):
                    for sub in ast.walk(node.target):
                        if isinstance(sub, ast.Name) and sub.id not in aliases:
                            aliases.add(sub.id)
                            changed = True
            elif isinstance(node, ast.Match):
                if _expr_references_any(node.subject, aliases):
                    for mc in node.cases:
                        for sub in ast.walk(mc.pattern):
                            if isinstance(sub, (ast.MatchAs, ast.MatchStar)) and sub.name and sub.name not in aliases:
                                aliases.add(sub.name)
                                changed = True
                            elif isinstance(sub, ast.MatchMapping) and sub.rest and sub.rest not in aliases:
                                aliases.add(sub.rest)
                                changed = True
    return aliases


def _collect_pytest_aliases(tree: ast.AST) -> set[str]:
    """Fixpoint collection of local variables/aliases derived from `pytest`."""
    return _collect_symbol_aliases(tree, {"pytest"})


def _is_allowed_test_decorator(dec: ast.expr) -> bool:
    """Strict allowlist for decorators on `def test_*`: ONLY `@pytest.mark.parametrize(...)`."""
    if not isinstance(dec, ast.Call):
        return False
    fn = dec.func
    if not isinstance(fn, ast.Attribute) or fn.attr != "parametrize":
        return False
    mark = fn.value
    if not isinstance(mark, ast.Attribute) or mark.attr != "mark":
        return False
    root = mark.value
    if not (isinstance(root, ast.Name) and root.id == "pytest"):
        return False
    for arg_node in [*dec.args, *(kw.value for kw in dec.keywords)]:
        for sub in ast.walk(arg_node):
            if isinstance(sub, ast.Attribute) and sub.attr in {"mark", "parametrize", "pytestmark"}:
                return False
            if isinstance(sub, ast.Name) and sub.id == "pytestmark":
                return False
    return True


def _enclosing_header_nodes(
    node: ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef,
) -> list[ast.AST]:
    """Return all AST subtrees of a def/class header that execute in the enclosing scope."""
    roots: list[ast.AST] = list(node.decorator_list)
    roots.extend(getattr(node, "type_params", ()))
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        roots.extend(node.args.defaults)
        roots.extend(d for d in node.args.kw_defaults if d is not None)
        if node.returns is not None:
            roots.append(node.returns)
        all_args = [
            *node.args.posonlyargs,
            *node.args.args,
            *node.args.kwonlyargs,
        ]
        if node.args.vararg is not None:
            all_args.append(node.args.vararg)
        if node.args.kwarg is not None:
            all_args.append(node.args.kwarg)
        for arg in all_args:
            if arg.annotation is not None:
                roots.append(arg.annotation)
    else:
        roots.extend(node.bases)
        roots.extend(node.keywords)
    return roots


def _check_enclosing_nodes(
    roots: list[ast.AST],
    rel: str,
    scope_label: str,
    fallback_lineno: int,
    *,
    is_test_file: bool,
) -> str | None:
    """Walk enclosing-scope expressions/statements without descending into nested def/class bodies."""
    def _is_protected(nm: str) -> bool:
        return _is_test_symbol_name(nm) or (is_test_file and nm == "pytest")

    stack: list[ast.AST] = list(roots)
    while stack:
        cur = stack.pop()
        if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if _is_protected(cur.name) or _is_noncanonical_test_fn_name(cur.name):
                return (
                    f"Forbidden conditional/compound-block test definition `{cur.name}` in "
                    f"{scope_label} of {rel}:{cur.lineno}"
                )
            stack.extend(_enclosing_header_nodes(cur))
            continue
        if isinstance(cur, ast.ClassDef):
            if is_test_file:
                return f"Forbidden class definition `{cur.name}` in test file {rel}:{cur.lineno} (use flat top-level def test_* functions)"
            stack.extend(_enclosing_header_nodes(cur))
            continue
        if isinstance(cur, ast.ExceptHandler):
            if cur.name and _is_protected(cur.name):
                return (
                    f"Forbidden test exception binding `{cur.name}` in "
                    f"{scope_label} of {rel}:{cur.lineno}"
                )
        elif isinstance(cur, ast.Name) and isinstance(cur.ctx, (ast.Store, ast.Del)):
            if _is_protected(cur.id):
                return (
                    f"Forbidden test/pytest rebinding/deletion/suppression `{cur.id}` in "
                    f"{scope_label} of {rel}:{getattr(cur, 'lineno', fallback_lineno)}"
                )
        elif isinstance(cur, ast.Import):
            for alias in cur.names:
                bound = alias.asname or alias.name.split(".", 1)[0]
                if bound == "pytest" and alias.name == "pytest" and alias.asname is None:
                    continue
                if _is_protected(bound):
                    return f"Forbidden test/pytest import binding `{bound}` in {scope_label} of {rel}:{cur.lineno}"
        elif isinstance(cur, ast.ImportFrom):
            for alias in cur.names:
                if alias.name == "*":
                    return f"Forbidden wildcard import in {scope_label} of {rel}:{cur.lineno}"
                bound = alias.asname or alias.name.split(".", 1)[0]
                if _is_protected(bound):
                    return f"Forbidden test/pytest import binding `{bound}` in {scope_label} of {rel}:{cur.lineno}"
        elif isinstance(cur, (ast.MatchAs, ast.MatchStar)):
            if cur.name and _is_protected(cur.name):
                return f"Forbidden test/pytest pattern binding `{cur.name}` in {scope_label} of {rel}:{fallback_lineno}"
        elif isinstance(cur, ast.MatchMapping):
            if cur.rest and _is_protected(cur.rest):
                return f"Forbidden test/pytest mapping binding `{cur.rest}` in {scope_label} of {rel}:{fallback_lineno}"
        stack.extend(ast.iter_child_nodes(cur))
    return None


def _extract_declared_pytest_targets(py_path: Path) -> list[str]:
    """Extract all declared top-level `def test_*` functions from a `test_*.py` AST."""
    tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=str(py_path))
    return [
        stmt.name
        for stmt in tree.body
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)) and stmt.name.startswith("test_")
    ]


def _verify_ast_collection_parity(
    test_files: list[Path],
    repo_root: Path,
    collected_symbols: set[tuple[str, str]],
) -> list[str]:
    """Fail closed if pytest silently drops any declared top-level `def test_*` function."""
    errors: list[str] = []
    for tf in test_files:
        rel_tf = tf.resolve().relative_to(repo_root).as_posix()
        expected_tests = _extract_declared_pytest_targets(tf)
        file_syms = {sym for r, sym in collected_symbols if r == rel_tf}
        for exp_test in expected_tests:
            if exp_test not in file_syms:
                errors.append(
                    f"Declared test `{rel_tf}::{exp_test}` was NOT collected by pytest"
                )
    return errors


def _check_scope_duplicate_and_rebinding(
    body: list[ast.stmt],
    rel: str,
    is_test_file: bool,
    scope_label: str,
) -> str | None:
    """Enforce flat top-level `def test_*` structure, no duplicate defs, and no enclosing-scope rebinding."""
    seen_defs: set[str] = set()
    for stmt in body:
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if is_test_file:
                if stmt.name == "__test__" or stmt.name == "pytest" or stmt.name.startswith("Test"):
                    return (
                        f"Forbidden cross-kind/suppression function definition `{stmt.name}` in "
                        f"{scope_label} of {rel}:{stmt.lineno}"
                    )
                if isinstance(stmt, ast.AsyncFunctionDef) and stmt.name.startswith("test"):
                    return f"Forbidden async test definition `{stmt.name}` (must be synchronous `def test_*`) in {rel}:{stmt.lineno}"
                if _is_test_symbol_name(stmt.name) and stmt.name in seen_defs:
                    return f"Duplicate test definition `{stmt.name}` in {scope_label} of {rel}:{stmt.lineno}"
                herr = _check_enclosing_nodes(
                    _enclosing_header_nodes(stmt), rel, scope_label, stmt.lineno, is_test_file=True
                )
                if herr:
                    return herr
            seen_defs.add(stmt.name)
        elif isinstance(stmt, ast.ClassDef):
            if is_test_file:
                return f"Forbidden class definition `{stmt.name}` in test file {rel}:{stmt.lineno} (use flat top-level def test_* functions)"
            seen_defs.add(stmt.name)
        elif is_test_file:
            serr = _check_enclosing_nodes([stmt], rel, scope_label, stmt.lineno, is_test_file=True)
            if serr:
                return serr
    return None


def _check_audit_python_ast(py_path: Path, repo_root: Path) -> str | None:
    """
    Strict allowlist AST gate on audit Python files:
    - Enforces flat top-level synchronous `def test_*` functions in `test_*.py` (no `class` statements).
    - Allows ONLY `@pytest.mark.parametrize(...)` decorators on `def test_*` functions.
    - Bans non-canonical `def test*` (without underscore) and `runTest` everywhere in `audits/`.
    - Bans `Test*`/`test*`/`__test__` classes, `unittest.TestCase` subclasses (including aliases), and
      any `def test*`/`runTest` methods inside classes across all helper modules in `audits/`.
    - Bans `pytest_plugins`/`pytest_*` hooks, `__test__`, wildcard `import *`, `pytest` rebinding in
      test files, duplicate/compound-block/enclosing-header rebinding or `del`, static `.test*`/`.pytest_*`
      attribute Store/Del, and forbidden introspection fixtures (`request`, `pytestconfig`, `monkeypatch`).
    """
    rel = py_path.relative_to(repo_root).as_posix()
    is_test_file = py_path.name.startswith("test_")
    try:
        tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=rel)
    except SyntaxError as exc:
        return f"Python syntax error in {rel}: {exc}"

    scope_err = _check_scope_duplicate_and_rebinding(tree.body, rel, is_test_file, "module")
    if scope_err:
        return scope_err

    tc_aliases = _collect_testcase_aliases(tree)
    pytest_aliases = _collect_pytest_aliases(tree)
    sys_aliases = _collect_symbol_aliases(tree, {"sys"}, import_module="sys")
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            if is_test_file:
                return f"Forbidden class definition `{node.name}` in test file {rel}:{node.lineno} (use flat top-level def test_* functions)"
            if node.name == "__test__" or node.name == "pytestmark" or node.name.startswith("Test") or node.name.startswith("test"):
                return f"Forbidden test-like class `{node.name}` in helper module {rel}:{node.lineno} (use flat top-level def test_* in test_*.py)"
            if any(_expr_references_any(b, tc_aliases) for b in node.bases):
                return f"Forbidden unittest.TestCase subclass `{node.name}` in {rel}:{node.lineno} (use flat top-level def test_* in test_*.py)"
            for sub_node in ast.walk(node):
                if isinstance(sub_node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if sub_node.name.startswith("test") or sub_node.name == "runTest":
                        return (
                            f"Forbidden test method `{sub_node.name}` inside class `{node.name}` in "
                            f"{rel}:{sub_node.lineno} (use flat top-level def test_* in test_*.py)"
                        )
            # Also reject direct class-body attribute/import/header-walrus bindings named test*/runTest
            cls_stack: list[ast.AST] = list(node.body)
            while cls_stack:
                cur_c = cls_stack.pop()
                if isinstance(cur_c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    cls_stack.extend(_enclosing_header_nodes(cur_c))
                    continue
                if isinstance(cur_c, ast.Name) and isinstance(cur_c.ctx, ast.Store):
                    if cur_c.id.startswith("test") or cur_c.id == "runTest":
                        return (
                            f"Forbidden test attribute binding `{cur_c.id}` inside class `{node.name}` in "
                            f"{rel}:{getattr(cur_c, 'lineno', node.lineno)}"
                        )
                elif isinstance(cur_c, (ast.Import, ast.ImportFrom)):
                    for alias in cur_c.names:
                        bound = alias.asname or alias.name.split(".", 1)[0]
                        if bound.startswith("test") or bound == "runTest":
                            return f"Forbidden test import binding `{bound}` inside class `{node.name}` in {rel}:{cur_c.lineno}"
                elif isinstance(cur_c, ast.ExceptHandler):
                    if cur_c.name and (cur_c.name.startswith("test") or cur_c.name == "runTest"):
                        return f"Forbidden test exception binding `{cur_c.name}` inside class `{node.name}` in {rel}:{cur_c.lineno}"
                elif isinstance(cur_c, (ast.MatchAs, ast.MatchStar)):
                    if cur_c.name and (cur_c.name.startswith("test") or cur_c.name == "runTest"):
                        return f"Forbidden test pattern binding `{cur_c.name}` inside class `{node.name}` in {rel}:{node.lineno}"
                elif isinstance(cur_c, ast.MatchMapping):
                    if cur_c.rest and (cur_c.rest.startswith("test") or cur_c.rest == "runTest"):
                        return f"Forbidden test mapping binding `{cur_c.rest}` inside class `{node.name}` in {rel}:{node.lineno}"
                cls_stack.extend(ast.iter_child_nodes(cur_c))
        if isinstance(node, ast.Name):
            if node.id == "pytestmark":
                return f"Forbidden `pytestmark` reference/binding in {rel}:{node.lineno}"
            if isinstance(node.ctx, ast.Store) and (
                node.id.startswith("pytest_") or node.id == "__test__"
            ):
                return f"Forbidden pytest hook or __test__ binding `{node.id}` in {rel}:{node.lineno}"
        elif isinstance(node, ast.Attribute):
            root_nm = _attr_root_name(node) or ""
            if node.attr == "pytestmark":
                return f"Forbidden `.pytestmark` access/modification in {rel}:{node.lineno}"
            if node.attr == "modules" and root_nm in sys_aliases:
                return f"Forbidden `sys.modules` access/modification in {rel}:{node.lineno}"
            if node.attr == "__dict__" and (root_nm in pytest_aliases or _is_test_symbol_name(root_nm)):
                return f"Forbidden `.__dict__` access on `{root_nm}` in {rel}:{node.lineno}"
            if isinstance(node.ctx, (ast.Store, ast.Del)):
                if (
                    node.attr.startswith("pytest_")
                    or node.attr in {"mark", "parametrize", "pytestmark"}
                    or _is_test_symbol_name(node.attr)
                    or _is_noncanonical_test_fn_name(node.attr)
                    or root_nm in pytest_aliases
                    or _is_test_symbol_name(root_nm)
                ):
                    return f"Forbidden pytest/test attribute modification `.{node.attr}` in {rel}:{node.lineno}"
        elif isinstance(node, ast.Subscript):
            if isinstance(node.ctx, (ast.Store, ast.Del)):
                root_nm = _attr_root_name(node) or ""
                if root_nm in pytest_aliases or _is_test_symbol_name(root_nm):
                    return f"Forbidden pytest/test subscript modification on `{root_nm}` in {rel}:{node.lineno}"
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.ExceptHandler)):
            nm = node.name or ""
            if nm.startswith("pytest_") or nm in {"__test__", "pytestmark"}:
                return f"Forbidden pytest hook or __test__/pytestmark definition `{nm}` in {rel}:{node.lineno}"
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if _is_noncanonical_test_fn_name(nm):
                    return (
                        f"Forbidden non-canonical test function/method `{nm}` "
                        f"(must use `test_*` naming; `runTest` is forbidden) in {rel}:{node.lineno}"
                    )
                if nm.startswith("test_"):
                    if not is_test_file:
                        return f"Forbidden unexecuted `def {nm}` in non-test helper module {rel}:{node.lineno} (place tests in test_*.py)"
                    if isinstance(node, ast.AsyncFunctionDef):
                        return f"Forbidden async test function `{nm}` in {rel}:{node.lineno} (use synchronous `def test_*`)"
                    if node not in tree.body:
                        return f"Forbidden nested/non-top-level test function `{nm}` in {rel}:{node.lineno}"
                    if (
                        node.args.defaults
                        or any(d is not None for d in node.args.kw_defaults)
                        or node.args.vararg is not None
                        or node.args.kwarg is not None
                    ):
                        return (
                            f"Forbidden default argument or *args/**kwargs on test function `{nm}` in {rel}:{node.lineno} "
                            "(use fixtures or @pytest.mark.parametrize instead)"
                        )
                    for dec in node.decorator_list:
                        if not _is_allowed_test_decorator(dec):
                            return (
                                f"Forbidden decorator on `{nm}` in {rel}:{node.lineno} "
                                "(only `@pytest.mark.parametrize(...)` is permitted on `def test_*`)"
                            )
                is_test_or_fixture = nm.startswith("test_") or _has_fixture_decorator(node)
                if is_test_or_fixture:
                    all_args = [
                        *node.args.posonlyargs,
                        *node.args.args,
                        *node.args.kwonlyargs,
                    ]
                    for arg in all_args:
                        if arg.arg in FORBIDDEN_PYTEST_FIXTURES:
                            return f"Forbidden pytest introspection fixture `{arg.arg}` on `{nm}` in {rel}:{node.lineno}"
        elif isinstance(node, ast.Import):
            for alias in node.names:
                root_pkg = alias.name.split(".", 1)[0]
                if root_pkg in {"unittest", "_pytest", "pluggy"}:
                    return f"Forbidden `{root_pkg}` import in {rel}:{node.lineno}"
                if root_pkg == "pytest" and (alias.name != "pytest" or alias.asname is not None):
                    return f"Forbidden aliased/submodule `pytest` import `{alias.name}` in {rel}:{node.lineno} (use plain `import pytest`)"
                bound = alias.asname or root_pkg
                if bound.startswith("pytest_") or bound in {"__test__", "pytestmark"}:
                    return f"Forbidden pytest hook or __test__/pytestmark import binding `{bound}` in {rel}:{node.lineno}"
        elif isinstance(node, ast.ImportFrom):
            mod_root = (node.module or "").split(".", 1)[0]
            if mod_root in {"unittest", "_pytest", "pytest", "pluggy"}:
                return f"Forbidden `from {node.module} import ...` in {rel}:{node.lineno} (use plain `import pytest`; unittest/_pytest/pluggy forbidden)"
            if mod_root == "sys" and any(alias.name == "modules" for alias in node.names):
                return f"Forbidden `from sys import modules` in {rel}:{node.lineno}"
            for alias in node.names:
                if alias.name == "*":
                    return f"Forbidden wildcard import in {rel}:{node.lineno}"
                bound = alias.asname or alias.name.split(".", 1)[0]
                if bound.startswith("pytest_") or bound in {"__test__", "pytestmark"}:
                    return f"Forbidden pytest hook or __test__/pytestmark import binding `{bound}` in {rel}:{node.lineno}"
        elif isinstance(node, ast.Call):
            is_dyn_imp = (
                (isinstance(node.func, ast.Name) and node.func.id == "__import__")
                or (isinstance(node.func, ast.Attribute) and node.func.attr == "import_module")
            )
            if is_dyn_imp and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                imp_root = node.args[0].value.split(".", 1)[0]
                if imp_root in {"unittest", "_pytest", "pytest", "pluggy"}:
                    return f"Forbidden dynamic import of `{node.args[0].value}` in {rel}:{node.lineno}"
        elif isinstance(node, (ast.MatchAs, ast.MatchStar)):
            if node.name and (node.name.startswith("pytest_") or node.name in {"__test__", "pytestmark"}):
                return f"Forbidden pytest hook or __test__/pytestmark pattern binding `{node.name}` in {rel}:{node.lineno}"
        elif isinstance(node, ast.MatchMapping):
            if node.rest and (node.rest.startswith("pytest_") or node.rest in {"__test__", "pytestmark"}):
                return f"Forbidden pytest hook or __test__/pytestmark mapping binding `{node.rest}` in {rel}:{node.lineno}"
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            for gname in node.names:
                if gname.startswith("pytest_") or gname in {"__test__", "pytestmark"} or (
                    is_test_file and (_is_test_symbol_name(gname) or gname == "pytest")
                ):
                    return f"Forbidden pytest/test scope declaration `{gname}` in {rel}:{node.lineno}"
    return None


def discover_python_suites(repo_root: Path) -> tuple[list[tuple[Path, list[Path]]], list[str]]:
    audits_dir = repo_root / "audits"
    scripts_dir = repo_root / "scripts"
    suites: list[tuple[Path, list[Path]]] = []
    errors: list[str] = []
    tracked_venv = _forbidden_tracked_venv_files(repo_root.resolve())
    if tracked_venv:
        errors.append(
            f"Forbidden git-tracked virtual environment / bytecode / extension / pyvenv.cfg / .pth / sitecustomize files: {tracked_venv}"
        )
    if audits_dir.is_symlink():
        return [], errors + ["Forbidden symlink at audits/"]
    if not audits_dir.is_dir():
        return [], errors + ["Missing audits/ directory"]

    # Reject pre-existing bytecode, compiled extensions, symlinks, or site hooks in scripts/ or top-level repo root
    for top_repo_entry in sorted(repo_root.iterdir()):
        nm_lc = top_repo_entry.name.lower()
        if (
            nm_lc in {"__pycache__", "sitecustomize", "usercustomize", "sitecustomize.py", "usercustomize.py", "pyvenv.cfg"}
            or nm_lc.endswith(FORBIDDEN_COMPILED_SUFFIXES)
        ):
            errors.append(
                f"Forbidden top-level bytecode/extension/hook artifact in repo root: {top_repo_entry.name}"
            )
    if scripts_dir.is_symlink():
        errors.append("Forbidden symlink at scripts/")
    elif scripts_dir.is_dir():
        for dirpath, dirnames, filenames in os.walk(scripts_dir, followlinks=False):
            dp = Path(dirpath)
            for d in sorted(dirnames):
                full_d = dp / d
                if full_d.is_symlink():
                    errors.append(f"Forbidden symlink directory under scripts/: {full_d.relative_to(repo_root).as_posix()}")
                if d.lower() in FORBIDDEN_PYTEST_DIRS:
                    errors.append(f"Forbidden bytecode/venv/shadow directory under scripts/: {full_d.relative_to(repo_root).as_posix()}")
            dirnames[:] = [d for d in sorted(dirnames) if d.lower() not in FORBIDDEN_PYTEST_DIRS and not (dp / d).is_symlink()]
            for fn in sorted(filenames):
                full_f = dp / fn
                if full_f.is_symlink():
                    errors.append(f"Forbidden symlink file under scripts/: {full_f.relative_to(repo_root).as_posix()}")
                fn_lc = fn.lower()
                if fn_lc in {"sitecustomize.py", "usercustomize.py", "pyvenv.cfg"} or fn_lc.endswith(FORBIDDEN_COMPILED_SUFFIXES):
                    errors.append(f"Forbidden bytecode/extension/hook file under scripts/: {full_f.relative_to(repo_root).as_posix()}")

    for top_entry in sorted(audits_dir.iterdir()):
        if top_entry.is_file() and top_entry.suffix.lower() == ".py":
            errors.append(
                f"Stray top-level Python file under audits/ is forbidden (use audits/<suite>/): "
                f"{top_entry.relative_to(repo_root).as_posix()}"
            )

    for dirpath, dirnames, filenames in os.walk(audits_dir, followlinks=False):
        dp = Path(dirpath)
        next_dirs: list[str] = []
        for d in sorted(dirnames):
            full_d = dp / d
            if full_d.is_symlink():
                errors.append(f"Forbidden symlink directory under audits/: {full_d.relative_to(repo_root).as_posix()}")
                continue
            d_lc = d.lower()
            if d_lc in FORBIDDEN_PYTEST_DIRS or (dp != audits_dir and _is_shadowing_module_name(d)):
                rel_d = full_d.relative_to(repo_root).as_posix()
                errors.append(f"Forbidden pytest/pluggy/venv/bytecode or stdlib-shadowing directory under audits/: {rel_d}")
                continue
            if d_lc == ".lake":
                if d != ".lake" or not (dp / "lakefile.toml").is_file():
                    errors.append(f"Forbidden .lake directory outside a Lean package: {full_d.relative_to(repo_root).as_posix()}")
                    continue
                for sub_root, sub_dirs, sub_files in os.walk(full_d, followlinks=False):
                    sr = Path(sub_root)
                    for sd in sorted(sub_dirs):
                        if (sr / sd).is_symlink():
                            errors.append(f"Forbidden symlink directory inside .lake/: {(sr / sd).relative_to(repo_root).as_posix()}")
                        if sd.lower() in FORBIDDEN_PYTEST_DIRS:
                            errors.append(f"Forbidden directory inside .lake/: {(sr / sd).relative_to(repo_root).as_posix()}")
                    for sf in sorted(sub_files):
                        if (sr / sf).is_symlink():
                            errors.append(f"Forbidden symlink file inside .lake/: {(sr / sf).relative_to(repo_root).as_posix()}")
                        sf_lc = sf.lower()
                        if sf_lc.endswith(".py") or sf_lc.endswith(FORBIDDEN_COMPILED_SUFFIXES):
                            errors.append(f"Forbidden Python/bytecode/extension file inside .lake/: {(sr / sf).relative_to(repo_root).as_posix()}")
                continue
            next_dirs.append(d)
        dirnames[:] = next_dirs
        for fn in sorted(filenames):
            full_f = dp / fn
            if full_f.is_symlink():
                errors.append(f"Forbidden symlink file under audits/: {full_f.relative_to(repo_root).as_posix()}")
            fn_lc = fn.lower()
            if fn_lc.endswith(".py") and not fn.endswith(".py"):
                rel = full_f.relative_to(repo_root).as_posix()
                errors.append(f"Forbidden non-lowercase .py extension under audits/ (must end with lowercase .py): {rel}")
            if fn_lc.endswith("_test.py") or fn_lc == "test.py" or (
                fn_lc.endswith(".py") and fn_lc.startswith("test_") and not fn.startswith("test_")
            ):
                rel = full_f.relative_to(repo_root).as_posix()
                errors.append(f"Forbidden non-canonical test filename under audits/ (use lowercase test_*.py): {rel}")
            if fn_lc in FORBIDDEN_PYTEST_FILES or fn_lc.endswith(FORBIDDEN_COMPILED_SUFFIXES):
                rel = full_f.relative_to(repo_root).as_posix()
                errors.append(f"Forbidden pytest hook/config/shadowing/bytecode/extension file under audits/: {rel}")

    for sub in sorted(audits_dir.iterdir()):
        if sub.is_symlink() or not sub.is_dir():
            continue
        py_files: list[Path] = []
        test_files: list[Path] = []
        for dirpath, dirnames, filenames in os.walk(sub, followlinks=False):
            dp = Path(dirpath)
            dirnames[:] = [
                d
                for d in sorted(dirnames)
                if d.lower() not in FORBIDDEN_PYTEST_DIRS and d.lower() != ".lake" and not (dp / d).is_symlink()
            ]
            for fn in sorted(filenames):
                if fn.endswith(".py"):
                    fp = dp / fn
                    if fp.is_symlink():
                        continue
                    if _is_shadowing_module_name(fp.stem):
                        errors.append(
                            f"Forbidden stdlib/framework-shadowing Python module under audits/: {fp.relative_to(repo_root).as_posix()}"
                        )
                    perr = _check_audit_python_ast(fp, repo_root)
                    if perr:
                        errors.append(perr)
                    py_files.append(fp)
                    if fn.startswith("test_"):
                        test_files.append(fp)
        if py_files:
            if not test_files:
                errors.append(f"Python audit directory {sub.name} has .py files but no test_*.py suite!")
            else:
                suites.append((sub, test_files))
    if not suites and not errors:
        errors.append("No Python audit test suites discovered under audits/*/")
    return suites, errors


def main(argv: list[str] | None = None) -> int:
    if sys.flags.optimize != 0:
        print("ERROR: Refusing to run Layer 1 pytest witness gate under Python optimize mode (-O / PYTHONOPTIMIZE).", file=sys.stderr)
        return 1
    if sys.pycache_prefix is not None:
        print(
            f"ERROR: Refusing to run Layer 1 pytest witness gate with PYTHONPYCACHEPREFIX set ({sys.pycache_prefix!r}).",
            file=sys.stderr,
        )
        return 1
    for env_var in ("PYTHONEXECUTABLE", "__PYVENV_LAUNCHER__"):
        if os.environ.get(env_var):
            print(
                f"ERROR: Refusing to run Layer 1 pytest witness gate with {env_var} set ({os.environ.get(env_var)!r}).",
                file=sys.stderr,
            )
            return 1
    args = sys.argv[1:] if argv is None else argv
    if args:
        if len(args) >= 5 and args[0] == "--suite-worker":
            expected_root = Path(__file__).resolve().parent.parent.resolve()
            repo_root = Path(args[1]).resolve()
            if repo_root != expected_root:
                print(
                    f"ERROR: --suite-worker repo_root {repo_root} does not match script repository root {expected_root}.",
                    file=sys.stderr,
                )
                return 1
            suite_dir = Path(args[2])
            report_dest = args[3]
            test_files = [Path(p) for p in args[4:]]
            try:
                return _run_suite_worker(repo_root, suite_dir, report_dest, test_files)
            except RuntimeError as exc:
                print(f"ERROR: {exc}", file=sys.stderr)
                return 1
        print(
            "ERROR: Invalid CLI arguments (expected no arguments or "
            "`--suite-worker <repo_root> <suite_dir> <report_dest> <test_file...>`).",
            file=sys.stderr,
        )
        return 1

    repo_root = Path(__file__).resolve().parent.parent
    try:
        repo_resolved = repo_root.resolve()
        _validate_runtime_environment(repo_resolved)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    suites, disc_errors = discover_python_suites(repo_root)
    if disc_errors:
        for err in disc_errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    all_passed_nodeids: list[str] = []
    all_passed_witnesses: set[tuple[str, str]] = set()
    script_self = str(Path(__file__).resolve())

    for suite_dir, test_files in suites:
        print(f"Running strict isolated pytest in {suite_dir.name} ({len(test_files)} test file(s))...")
        env = dict(os.environ)
        for bad_env in _WORKER_FORBIDDEN_ENV:
            env.pop(bad_env, None)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PYTHONNOUSERSITE"] = "1"
        env["PYTHONSAFEPATH"] = "1"
        env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"

        r_fd, w_fd = os.pipe()
        os.set_inheritable(r_fd, False)
        nonce_r_fd, nonce_w_fd = os.pipe()
        os.set_inheritable(nonce_w_fd, False)
        nonce = secrets.token_hex(32)
        nonce_bytes = nonce.encode("ascii")
        # Deliver the HMAC key strictly over a one-shot inherited pipe that the worker drains
        # and closes before importing pytest — NEVER in child process envp or argv (preventing
        # recovery via `ps -E` on macOS or `/proc/self/environ` on Linux).
        env.pop("_SQG_REPORT_NONCE", None)
        try:
            payload_nonce = nonce_bytes + b"\n"
            written = 0
            while written < len(payload_nonce):
                n = os.write(nonce_w_fd, payload_nonce[written:])
                if n <= 0:
                    raise OSError("Short write to HMAC nonce pipe")
                written += n
        finally:
            os.close(nonce_w_fd)
        raw_chunks: list[bytes] = []
        proc: subprocess.Popen[bytes] | None = None
        try:
            try:
                proc = subprocess.Popen(
                    [
                        sys.executable,
                        "-P",
                        "-B",
                        "-s",
                        script_self,
                        "--suite-worker",
                        str(repo_root),
                        str(suite_dir.resolve()),
                        f"fd:{w_fd}:{nonce_r_fd}",
                        *[str(tf.resolve()) for tf in test_files],
                    ],
                    cwd=repo_root,
                    env=env,
                    pass_fds=(w_fd, nonce_r_fd),
                )
            finally:
                os.close(w_fd)
                os.close(nonce_r_fd)
            while True:
                chunk = os.read(r_fd, 65536)
                if not chunk:
                    break
                raw_chunks.append(chunk)
        finally:
            os.close(r_fd)
        assert proc is not None
        proc.wait()

        raw_bytes = b"".join(raw_chunks)
        if not raw_bytes:
            print(
                f"ERROR: Isolated pytest worker for {suite_dir.name} failed without producing an authenticated report (rc={proc.returncode})",
                file=sys.stderr,
            )
            return proc.returncode or 1

        try:
            raw_text = raw_bytes.decode("utf-8")
        except UnicodeDecodeError as exc:
            print(
                f"ERROR: Invalid UTF-8 in report pipe for {suite_dir.name}: {exc}",
                file=sys.stderr,
            )
            return proc.returncode or 1

        streamed_events: dict[str, list[str]] = {}
        streamed_pyfunc_passed: set[str] = set()
        final_payloads: list[dict] = []
        for line_no, raw_line in enumerate(raw_text.splitlines(), start=1):
            if not raw_line.strip():
                continue
            try:
                envelope = _loads_strict_json(raw_line)
            except (json.JSONDecodeError, ValueError) as exc:
                print(
                    f"ERROR: Malformed JSON on report pipe for {suite_dir.name} line {line_no}: {exc}",
                    file=sys.stderr,
                )
                return 1
            if not isinstance(envelope, dict) or "data" not in envelope or not isinstance(envelope.get("hmac"), str):
                print(
                    f"ERROR: Malformed authenticated report envelope for {suite_dir.name} line {line_no}",
                    file=sys.stderr,
                )
                return 1
            data_obj = envelope["data"]
            canonical = json.dumps(data_obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
            expected_sig = hmac.new(nonce_bytes, canonical, hashlib.sha256).hexdigest()
            if not hmac.compare_digest(expected_sig, envelope["hmac"]):
                print(
                    f"ERROR: HMAC verification failed on report pipe for {suite_dir.name} line {line_no}",
                    file=sys.stderr,
                )
                return 1
            if not isinstance(data_obj, dict):
                print(
                    f"ERROR: Invalid authenticated report record for {suite_dir.name} line {line_no}",
                    file=sys.stderr,
                )
                return 1
            kind = data_obj.get("kind")
            if kind == "event":
                ev_name = str(data_obj.get("event", "unknown"))
                ev_val = str(data_obj.get("value", ""))
                streamed_events.setdefault(ev_name, []).append(ev_val)
            elif kind == "pyfunc_passed" and isinstance(data_obj.get("nodeid"), str):
                streamed_pyfunc_passed.add(data_obj["nodeid"])
            elif kind == "final" and isinstance(data_obj.get("payload"), dict):
                final_payloads.append(data_obj["payload"])
            else:
                print(
                    f"ERROR: Unexpected report pipe record kind in {suite_dir.name} line {line_no}: {kind!r}",
                    file=sys.stderr,
                )
                return 1

        if streamed_events:
            print(
                f"ERROR: Real-time violation event(s) streamed from {suite_dir.name}: {streamed_events}",
                file=sys.stderr,
            )
            return proc.returncode or 1
        if len(final_payloads) != 1:
            print(
                f"ERROR: Expected exactly 1 final authenticated report from {suite_dir.name}, got {len(final_payloads)} (rc={proc.returncode})",
                file=sys.stderr,
            )
            return proc.returncode or 1

        rep = final_payloads[0]
        if rep.get("forbidden_plugins"):
            print(
                f"ERROR: Disallowed/post-configure pytest plugin(s) forbidden in Layer 1 CI ({suite_dir.name}): {rep['forbidden_plugins']}",
                file=sys.stderr,
            )
            return 1
        if rep.get("skipped_plugins"):
            print(
                f"ERROR: Skipped pytest plugin(s) forbidden in Layer 1 CI ({suite_dir.name}): {rep['skipped_plugins']}",
                file=sys.stderr,
            )
            return 1
        if proc.returncode != 0 or rep.get("rc", 1) != 0:
            print(f"ERROR: pytest failed in {suite_dir.name} (rc={proc.returncode})", file=sys.stderr)
            return proc.returncode or int(rep.get("rc", 1)) or 1
        if rep.get("collect_skipped"):
            print(
                f"ERROR: Collection-stage skipped modules/tests forbidden in Layer 1 CI ({suite_dir.name}): {rep['collect_skipped']}",
                file=sys.stderr,
            )
            return 1
        if rep.get("collect_failed"):
            print(
                f"ERROR: Collection-stage failures in {suite_dir.name}: {rep['collect_failed']}",
                file=sys.stderr,
            )
            return 1
        if rep.get("deselected"):
            print(
                f"ERROR: Deselected tests are forbidden in Layer 1 CI ({suite_dir.name}): {rep['deselected']}",
                file=sys.stderr,
            )
            return 1
        if rep.get("skipped"):
            print(
                f"ERROR: Skipped tests are forbidden in Layer 1 CI ({suite_dir.name}): {rep['skipped']}",
                file=sys.stderr,
            )
            return 1
        if rep.get("xfailed"):
            print(
                f"ERROR: Xfailed/xpassed tests are forbidden in Layer 1 CI ({suite_dir.name}): {rep['xfailed']}",
                file=sys.stderr,
            )
            return 1
        if rep.get("failed"):
            print(
                f"ERROR: Failed tests recorded in {suite_dir.name}: {rep['failed']}",
                file=sys.stderr,
            )
            return 1
        if rep.get("session_finished") is not True or rep.get("session_exitstatus") != 0 or rep.get("session_shouldstop"):
            print(
                f"ERROR: Pytest session in {suite_dir.name} did not finish cleanly "
                f"(finished={rep.get('session_finished')}, exitstatus={rep.get('session_exitstatus')}, "
                f"shouldstop={rep.get('session_shouldstop')})",
                file=sys.stderr,
            )
            return 1

        collected = rep.get("collected_nodeids", [])
        collected_set = set(collected)
        passed = rep.get("passed_nodeids", [])
        setup_passed = set(rep.get("setup_passed", []))
        call_passed = set(rep.get("call_passed", []))
        pyfunc_passed = set(rep.get("pyfunc_passed", []))
        teardown_passed = set(rep.get("teardown_passed", []))
        collected_files = rep.get("collected_files", {})
        collected_symbols = {
            (str(pair[0]), str(pair[1]))
            for pair in rep.get("collected_symbols", [])
            if isinstance(pair, (list, tuple)) and len(pair) == 2
        }
        if not collected:
            print(f"ERROR: Suite {suite_dir.name} collected zero pytest items", file=sys.stderr)
            return 1
        for tf in test_files:
            rel_tf = tf.resolve().relative_to(repo_root).as_posix()
            if collected_files.get(rel_tf, 0) < 1:
                print(
                    f"ERROR: Discovered test file {rel_tf} collected zero pytest cases",
                    file=sys.stderr,
                )
                return 1
        parity_errors = _verify_ast_collection_parity(test_files, repo_root, collected_symbols)
        if parity_errors:
            for perr in parity_errors:
                print(f"ERROR: {perr}", file=sys.stderr)
            return 1
        if (
            len(passed) != len(collected)
            or len(collected_set) != len(collected)
            or setup_passed != collected_set
            or call_passed != collected_set
            or pyfunc_passed != collected_set
            or streamed_pyfunc_passed != collected_set
            or teardown_passed != collected_set
        ):
            missing_setup = sorted(collected_set - setup_passed)
            missing_call = sorted(collected_set - call_passed)
            missing_pyfunc = sorted(collected_set - pyfunc_passed)
            missing_streamed = sorted(collected_set - streamed_pyfunc_passed)
            missing_teardown = sorted(collected_set - teardown_passed)
            print(
                f"ERROR: Incomplete test-phase completion in {suite_dir.name} "
                f"(collected={len(collected)}, missing setup={missing_setup}, "
                f"missing call={missing_call}, missing pyfunc={missing_pyfunc}, "
                f"missing streamed_pyfunc={missing_streamed}, missing teardown={missing_teardown})",
                file=sys.stderr,
            )
            return 1

        all_passed_nodeids.extend(f"{suite_dir.name}::{nid}" for nid in passed)
        for rel, base_fn in rep.get("passed_witnesses", []):
            all_passed_witnesses.add((rel, base_fn))

    # Verify every symbolic/numerical Layer 1 witness in campaigns/*/claims.json actually PASSED
    # (rejecting any symlinked campaigns/ directory, campaign subdir, or claims.json and failing closed on 0 files).
    repo_real = repo_root.resolve()
    campaigns_dir = repo_real / "campaigns"
    if campaigns_dir.is_symlink() or not campaigns_dir.is_dir():
        print("ERROR: Missing or symlinked campaigns/ directory", file=sys.stderr)
        return 1
    claims_files: list[Path] = []
    for entry in sorted(campaigns_dir.iterdir()):
        if entry.is_symlink():
            print(f"ERROR: Forbidden symlink in campaigns/: {entry.name}", file=sys.stderr)
            return 1
        if not entry.is_dir():
            continue
        cp = entry / "claims.json"
        if cp.is_symlink():
            print(f"ERROR: Forbidden symlink in campaign path: campaigns/{entry.name}/claims.json", file=sys.stderr)
            return 1
        if cp.exists():
            cp_real = cp.resolve()
            if not cp_real.is_file() or not cp_real.is_relative_to(repo_real):
                print(f"ERROR: Invalid campaign claims file: campaigns/{entry.name}/claims.json", file=sys.stderr)
                return 1
            claims_files.append(cp_real)
    if not claims_files:
        print("ERROR: No campaign claims.json files found under campaigns/", file=sys.stderr)
        return 1

    missing: list[str] = []
    checked_count = 0
    for claims_path in claims_files:
        try:
            data = _loads_strict_json(claims_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, ValueError) as exc:
            print(f"ERROR: Invalid JSON in {claims_path.relative_to(repo_real).as_posix()}: {exc}", file=sys.stderr)
            return 1
        if not isinstance(data, dict):
            print(f"ERROR: Expected JSON object in {claims_path.relative_to(repo_real).as_posix()}", file=sys.stderr)
            return 1
        for claim in data.get("claims", []):
            cid = claim.get("id", "?")
            for idx, w in enumerate(claim.get("layer1_witnesses", [])):
                if not isinstance(w, dict) or w.get("kind") not in {"symbolic", "numerical"}:
                    continue
                checked_count += 1
                key = (w.get("file", ""), w.get("symbol", ""))
                if key not in all_passed_witnesses:
                    missing.append(
                        f"Claim {cid} layer1_witnesses[{idx}]: ({key[0]}::{key[1]}) did NOT execute and pass in pytest"
                    )
    if checked_count < 1:
        print("ERROR: Zero symbolic/numerical Layer 1 witnesses discovered across campaigns/*/claims.json", file=sys.stderr)
        return 1
    if missing:
        for err in missing:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(
        f"Verified {len(suites)} isolated Python audit suite(s) ({len(all_passed_nodeids)} passed test cases, "
        f"0 skipped, 0 deselected, 0 xfailed; all {checked_count} symbolic/numerical Layer 1 witnesses executed & passed)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
