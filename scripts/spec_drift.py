#!/usr/bin/env python3
"""Report where ``openapi.yaml`` and another copy of the contract disagree.

Why this exists
---------------
The API is built against its own copy of the contract, kept with its code. This repository
publishes ``openapi.yaml``. Both were edited by hand, in separate pull requests, and nothing
compared them. Read side by side on 2026-12-27, they agreed on every parameter and property
name, but 38 of 49 operations were worded differently and four paths of the other copy had no
entry here. A structural difference is the kind a reader cannot see, so this script lists every
one. It never edits either file.

What it compares
----------------
- paths and operations (method and path, with path parameter names ignored)
- the parameters of each operation, by ``in`` and ``name``, and whether each is required
- property names: of every component schema, and of the inline 200 response of each operation,
  walked through nested objects, array items and ``allOf``
- the values of every enum both copies define on the same field or parameter
- the key sentences of "Compatibility within v1" in both descriptions

``--repo-spec PATH`` compares with the API's own copy. ``--base-spec PATH`` compares with an
earlier published spec instead: then a value on a field the earlier spec had is listed as
added, and anything the earlier spec had and this one lacks is listed as removed.

Usage:
    python scripts/spec_drift.py --repo-spec PATH
    python scripts/spec_drift.py --repo-spec PATH --json
    python scripts/spec_drift.py --base-spec PATH
    python scripts/spec_drift.py --repo-spec PATH --spec other.yaml

Exit status: 0 when nothing differs outside the allow list, 1 when something does, 2 when a
file cannot be read as an OpenAPI document.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "openapi.yaml"
METHODS = ("get", "put", "post", "delete", "patch", "options", "head", "trace")

# Paths the other copy may hold and this one leaves out on purpose. The four board paths serve
# HTML pages and their own JSON, which the other copy itself calls "not part of the versioned
# JSON contract". Every other path difference is reported.
ALLOWED_ONLY_IN_REPO = frozenset({"/proof", "/proof/data", "/window", "/window/data"})

# The sentences of "Compatibility within v1" that must read the same in both descriptions.
KEY_SENTENCES = (
    "We may add endpoints, optional parameters, fields, values in a vocabulary marked open, "
    "and channels or message types you must ask for.",
    "We do not remove or rename a field, change its type or meaning, or make an optional "
    "parameter required.",
    "We do not send a new message type on a channel you already subscribe to unless you "
    "asked for it.",
    "Your client should ignore unknown fields and unknown message types, and treat an unknown "
    "open value as \"other\".",
    "When we plan to retire something we mark it deprecated in the changelog, with the date "
    "it stops.",
    "The old behaviour stays for at least 90 days after that entry.",
    "Four vocabularies are closed: the fixture `status`, `tier`, the sides `1` and `2`, "
    "and `format`. Every other vocabulary in this reference is open, the match `outcome` "
    "included.",
)

_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


class SpecError(Exception):
    """A file that is not an OpenAPI document this script can read."""


def load(path: Path) -> dict[str, Any]:
    try:
        doc = yaml.load(path.read_text(encoding="utf-8"), Loader=_LOADER)  # noqa: S506
    except (OSError, yaml.YAMLError) as exc:
        raise SpecError(f"{path}: {exc}") from exc
    if not isinstance(doc, dict) or not isinstance(doc.get("paths"), dict):
        raise SpecError(f"{path}: not an OpenAPI document (no paths)")
    return doc


def _template(path: str) -> str:
    """``/matches/{matchId}`` and ``/matches/{match_id}`` are one path."""
    return re.sub(r"\{[^}]+\}", "{}", path)


def _deref(node: Any, spec: dict[str, Any]) -> Any:
    """Follow a local ``$ref`` (one hop at a time, cycles stop)."""
    seen = set()
    while isinstance(node, dict) and isinstance(node.get("$ref"), str) and node["$ref"].startswith("#/"):
        ref = node["$ref"]
        if ref in seen:
            return {}
        seen.add(ref)
        target: Any = spec
        for part in ref[2:].split("/"):
            target = target.get(part, {}) if isinstance(target, dict) else {}
        node = target
    return node


def operations(spec: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """``"GET /matches/{}"`` -> operation, with the path item's own parameters merged in."""
    out = {}
    for path, item in spec["paths"].items():
        if not isinstance(item, dict):
            continue
        shared = item.get("parameters", [])
        for method, op in item.items():
            if method in METHODS and isinstance(op, dict):
                out[f"{method.upper()} {_template(path)}"] = {**op, "_shared": shared, "_path": path}
    return out


def parameters(op: dict[str, Any], spec: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """``"query:status"`` -> the resolved parameter object. Operation parameters win."""
    out = {}
    for raw in list(op.get("_shared", [])) + list(op.get("parameters", [])):
        prm = _deref(raw, spec)
        if isinstance(prm, dict) and prm.get("name"):
            out[f"{prm.get('in', '?')}:{prm['name']}"] = prm
    return out


def _props(schema: Any) -> dict[str, Any]:
    props: dict[str, Any] = {}
    if not isinstance(schema, dict):
        return props
    for branch in schema.get("allOf", []):
        if isinstance(branch, dict) and isinstance(branch.get("properties"), dict):
            props.update(branch["properties"])
    if isinstance(schema.get("properties"), dict):
        props.update(schema["properties"])
    return props


def fields(schema: Any, spec: dict[str, Any], prefix: str = "", depth: int = 0) -> dict[str, Any]:
    """Every property path of an inline schema: ``meta.alignment``, ``data[].id``.

    A named component is not entered: it is compared once, under its own name, so a schema used
    in forty places is not reported forty times. ``allOf`` branches that are references are
    entered, because their properties are the composed schema's own."""
    out: dict[str, Any] = {}
    if depth > 8 or not isinstance(schema, dict):
        return out
    merged = dict(schema)
    for branch in schema.get("allOf", []):
        branch = _deref(branch, spec)
        if isinstance(branch, dict):
            merged.setdefault("properties", {})
            merged["properties"] = {**_props(branch), **merged.get("properties", {})}
    for name, sub in _props(merged).items():
        path = f"{prefix}{name}"
        out[path] = sub
        if isinstance(sub, dict) and "$ref" not in sub:
            out.update(fields(sub, spec, f"{path}.", depth + 1))
            items = sub.get("items")
            if isinstance(items, dict) and "$ref" not in items:
                out.update(fields(items, spec, f"{path}[].", depth + 1))
    items = schema.get("items")
    if not prefix and isinstance(items, dict) and "$ref" not in items:
        out.update(fields(items, spec, "[].", depth + 1))
    return out


def _enum(node: Any) -> list[Any] | None:
    """The enum of a field, or of its array items."""
    if not isinstance(node, dict):
        return None
    if isinstance(node.get("enum"), list):
        return node["enum"]
    items = node.get("items")
    if isinstance(items, dict) and isinstance(items.get("enum"), list):
        return items["enum"]
    return None


def _ok_schema(op: dict[str, Any], spec: dict[str, Any]) -> Any:
    responses = op.get("responses", {}) or {}
    ok = _deref(responses.get("200") or responses.get(200) or {}, spec)
    content = ok.get("content", {}) if isinstance(ok, dict) else {}
    return (content.get("application/json") or {}).get("schema", {})


def _ref_name(node: Any) -> str | None:
    ref = node.get("$ref") if isinstance(node, dict) else None
    return ref.rsplit("/", 1)[-1] if isinstance(ref, str) and ref.startswith("#/components/schemas/") else None


def _schema_refs(node: Any, spec: dict[str, Any], seen: set[str] | None = None) -> set[str]:
    """Every component schema a node reaches through ``$ref``, transitively."""
    seen = set() if seen is None else seen
    if isinstance(node, dict):
        name = _ref_name(node)
        if name and name not in seen:
            seen.add(name)
            _schema_refs(spec.get("components", {}).get("schemas", {}).get(name), spec, seen)
        for value in node.values():
            _schema_refs(value, spec, seen)
    elif isinstance(node, list):
        for value in node:
            _schema_refs(value, spec, seen)
    return seen


def _allowed_schemas(spec: dict[str, Any]) -> set[str]:
    """Schemas the allow-listed paths use and no other path does."""
    allowed, used = set(), set()
    for path, item in spec["paths"].items():
        (allowed if path in ALLOWED_ONLY_IN_REPO else used).update(_schema_refs(item, spec))
    return allowed - used


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text or "")


def compare(ours: dict[str, Any], other: dict[str, Any], *, base: bool = False) -> list[dict[str, str]]:
    """Every difference, as ``{kind, where, detail}``. ``other`` is the repo copy or the base."""
    found: list[dict[str, str]] = []
    theirs_label = "an earlier release" if base else "the repo spec"

    def add(kind: str, where: str, detail: str) -> None:
        found.append({"kind": kind, "where": where, "detail": detail})

    # Paths and operations.
    ours_paths = {_template(p): p for p in ours["paths"]}
    other_paths = {_template(p): p for p in other["paths"]}
    for t in sorted(set(other_paths) - set(ours_paths)):
        if not base and other_paths[t] in ALLOWED_ONLY_IN_REPO:
            continue
        add("removed" if base else "path", other_paths[t], f"in {theirs_label}, not in this spec")
    for t in sorted(set(ours_paths) - set(other_paths)):
        if not base:
            add("path", ours_paths[t], f"in this spec, not in {theirs_label}")
    ours_ops, other_ops = operations(ours), operations(other)
    for key in sorted(set(other_ops) - set(ours_ops)):
        if _template(other_ops[key]["_path"]) in ours_paths:
            add("removed" if base else "operation", key, f"in {theirs_label}, not in this spec")
    for key in sorted(set(ours_ops) - set(other_ops)):
        if not base and _template(ours_ops[key]["_path"]) in other_paths:
            add("operation", key, f"in this spec, not in {theirs_label}")

    # Parameters, their required flag and their enums, for operations both define.
    for key in sorted(set(ours_ops) & set(other_ops)):
        mine, yours = parameters(ours_ops[key], ours), parameters(other_ops[key], other)
        for name in sorted(set(yours) - set(mine)):
            add("removed" if base else "parameter", f"{key} {name}", f"in {theirs_label}, not in this spec")
        for name in sorted(set(mine) - set(yours)):
            if not base:
                add("parameter", f"{key} {name}", f"in this spec, not in {theirs_label}")
        for name in sorted(set(mine) & set(yours)):
            a, b = bool(mine[name].get("required")), bool(yours[name].get("required"))
            if a != b:
                kind = "required" if base else "parameter"
                add(kind, f"{key} {name}", f"required {a} here, {b} in {theirs_label}")
            _enum_diff(add, f"{key} {name}", _enum(_deref(mine[name].get("schema"), ours)),
                       _enum(_deref(yours[name].get("schema"), other)), theirs_label, base)
        # The 200 response. When both name the same component it is compared once, below. When
        # one copy names a component and the other writes the object inline, the two bodies are
        # compared field by field, so the same shape written two ways is not a difference.
        a, b = _ok_schema(ours_ops[key], ours), _ok_schema(other_ops[key], other)
        if not (_ref_name(a) and _ref_name(a) == _ref_name(b)):
            _field_diff(add, f"{key} 200", fields(_deref(a, ours), ours),
                        fields(_deref(b, other), other), theirs_label, base)

    # Component schemas.
    mine_s = ours.get("components", {}).get("schemas", {}) or {}
    yours_s = other.get("components", {}).get("schemas", {}) or {}
    skip = set() if base else _allowed_schemas(other)
    for name in sorted(set(yours_s) - set(mine_s) - skip):
        add("removed" if base else "schema", name, f"in {theirs_label}, not in this spec")
    for name in sorted(set(mine_s) - set(yours_s)):
        if not base:
            add("schema", name, f"in this spec, not in {theirs_label}")
    for name in sorted(set(mine_s) & set(yours_s)):
        a, b = _deref(mine_s[name], ours), _deref(yours_s[name], other)
        _field_diff(add, name, fields(a, ours), fields(b, other), theirs_label, base)
        _enum_diff(add, name, _enum(a), _enum(b), theirs_label, base)

    # The compatibility statement, in both descriptions.
    if not base:
        for label, doc in (("this spec", ours), (theirs_label, other)):
            text = _norm((doc.get("info") or {}).get("description", ""))
            for sentence in KEY_SENTENCES:
                if sentence not in text:
                    add("statement", label, f"info.description lacks: {sentence}")
    return found


def _field_diff(add, where: str, mine: dict[str, Any], yours: dict[str, Any], label: str, base: bool) -> None:
    for f in sorted(set(yours) - set(mine)):
        add("removed" if base else "property", f"{where}.{f}", f"in {label}, not in this spec")
    for f in sorted(set(mine) - set(yours)):
        if not base:
            add("property", f"{where}.{f}", f"in this spec, not in {label}")
    for f in sorted(set(mine) & set(yours)):
        _enum_diff(add, f"{where}.{f}", _enum(mine[f]), _enum(yours[f]), label, base)


def _enum_diff(add, where: str, mine: list[Any] | None, yours: list[Any] | None, label: str, base: bool) -> None:
    """Values one copy adds to a field both define. A field with an enum in only one copy is
    reported too: that is a closed list on one side and a free value on the other."""
    if mine is None and yours is None:
        return
    if mine is None or yours is None:
        add("enum", where, "an enum here only" if yours is None else f"an enum in {label} only")
        return
    gained = [v for v in mine if v not in yours]
    lost = [v for v in yours if v not in mine]
    if gained:
        lead = f"values added since {label}: " if base else "values here only: "
        add("enum", where, lead + _values(gained))
    if lost:
        add("removed" if base else "enum", where, f"values in {label} only: {_values(lost)}")


def _values(values: list[Any]) -> str:
    return ", ".join("null" if v is None else str(v) for v in values)


def report(found: list[dict[str, str]], title: str) -> str:
    lines = [title, ""]
    if not found:
        lines.append("No difference outside the allow list.")
        return "\n".join(lines)
    by_kind: dict[str, list[dict[str, str]]] = {}
    for f in found:
        by_kind.setdefault(f["kind"], []).append(f)
    for kind in sorted(by_kind):
        rows = by_kind[kind]
        lines.append(f"{kind} ({len(rows)})")
        for r in rows:
            lines.append(f"  {r['where']}: {r['detail']}")
        lines.append("")
    lines.append(f"{len(found)} differences in {len(by_kind)} kinds.")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--repo-spec", type=Path, help="the API's own copy of the contract")
    group.add_argument("--base-spec", type=Path, help="an earlier published spec")
    ap.add_argument("--spec", type=Path, default=SPEC, help="the spec to check (default: openapi.yaml)")
    ap.add_argument("--json", action="store_true", help="print the differences as JSON")
    args = ap.parse_args(argv)
    other_path = args.repo_spec or args.base_spec
    try:
        ours, other = load(args.spec), load(other_path)
    except SpecError as exc:
        print(f"spec_drift: {exc}", file=sys.stderr)
        return 2
    base = args.base_spec is not None
    found = compare(ours, other, base=base)
    if args.json:
        print(json.dumps(found, indent=1))
    else:
        mode = "against an earlier release" if base else "against the repo spec"
        print(report(found, f"spec_drift {mode}: {args.spec.name} "
                            f"{(ours.get('info') or {}).get('version')} and {other_path.name} "
                            f"{(other.get('info') or {}).get('version')}"))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
