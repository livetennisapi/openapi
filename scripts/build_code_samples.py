#!/usr/bin/env python3
"""Write the official-client code samples into ``openapi.yaml``.

Every operation in the spec gets an ``x-codeSamples`` list: a curl call, then
one sample for each official client that has a method for it. The interactive
reference shows each sample as a language tab next to the operation.

The samples are generated from ``code-samples/sdk-methods.yaml``, which records
the real method name and call of each client for each operationId. A client
with no method for an operation gets no sample there.

The samples are written straight into ``openapi.yaml``, under the
``operationId`` line of each operation. Only those blocks change. The rest of
the file keeps its comments and layout.

Usage:
    python scripts/build_code_samples.py              # Rewrite the samples in openapi.yaml.
    python scripts/build_code_samples.py --check      # Exit 1 when the map or the samples are out of step.
    python scripts/build_code_samples.py --coverage   # Print which client covers which operation.

``scripts/build_reference.py`` runs the same check. So CI fails when an
operation has no entry in the map, or when the map names an operationId the
spec lacks. It also fails when the samples in the spec are stale.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlencode

import yaml

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "openapi.yaml"
METHODS = ROOT / "code-samples" / "sdk-methods.yaml"

HTTP_METHODS = ("get", "put", "post", "delete", "options", "head", "patch", "trace")
# The order of the tabs. curl first, then the clients in the order the client
# libraries page lists them.
CLIENT_ORDER = ("python", "js", "go", "php", "dotnet", "dart", "swift", "r")
ENTRY_KEYS = {"call", "print", "returns"}
OPERATION_KEYS = {"result", "params", "body", *CLIENT_ORDER}
KEY_ENV = "LIVETENNISAPI_KEY"
# A result name becomes a variable in every language, so it must not be a keyword in any of them.
RESERVED = {
    "as", "async", "await", "break", "case", "catch", "chan", "class", "const", "continue",
    "default", "defer", "delete", "do", "else", "enum", "export", "extends", "false", "final",
    "for", "func", "function", "go", "goto", "if", "import", "in", "interface", "is", "let",
    "map", "new", "nil", "null", "object", "package", "private", "public", "range", "repeat",
    "return", "select", "self", "static", "string", "struct", "super", "switch", "this", "throw",
    "true", "try", "type", "var", "void", "while", "with", "yield",
}

# The block this script owns. It sits right under the operationId line, at the
# same indent, and runs until the next line that is no deeper than that.
OP_INDENT = " " * 6
BLOCK_KEY = "x-codeSamples"
OPERATION_ID_LINE = re.compile(r"^      operationId: (\S+)\s*$")


class MapError(Exception):
    """The method map and the spec disagree, or the map is malformed."""


# --------------------------------------------------------------------- loading


# libyaml's parser reads the 516 KB spec about ten times faster than the pure Python one,
# with the same result. The checks parse it several times per run, so CI uses it.
# Without libyaml (a PyYAML build without the C extension) the pure Python loader runs.
SAFE_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


class _UniqueKeyLoader(SAFE_LOADER):
    """A safe loader that refuses a repeated key instead of keeping the last one."""


def _unique_mapping(loader: yaml.SafeLoader, node: yaml.MappingNode, deep: bool = False) -> dict[Any, Any]:
    seen = set()
    for key_node, _value in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in seen:
            raise MapError(f"line {key_node.start_mark.line + 1}: the key {key!r} appears twice")
        seen.add(key)
    return loader.construct_mapping(node, deep=deep)


_UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _unique_mapping)


def load_methods(path: Path = METHODS) -> dict[str, Any]:
    try:
        data = yaml.load(path.read_text(encoding="utf-8"), Loader=_UniqueKeyLoader)  # noqa: S506
    except yaml.YAMLError as exc:
        raise MapError(f"{path.name} is not valid YAML: {exc}") from exc
    if not isinstance(data, dict):
        raise MapError(f"{path.name} is not a mapping")
    return data


def spec_operations(spec: dict[str, Any]) -> dict[str, tuple[str, str, dict[str, Any]]]:
    """operationId -> (HTTP method, path, operation object)."""
    ops: dict[str, tuple[str, str, dict[str, Any]]] = {}
    for path, item in spec.get("paths", {}).items():
        for method, op in item.items():
            if method in HTTP_METHODS and isinstance(op, dict) and op.get("operationId"):
                ops[op["operationId"]] = (method, path, op)
    return ops


def _parameters(spec: dict[str, Any], path: str, op: dict[str, Any]) -> list[dict[str, Any]]:
    """The operation's parameters with each $ref resolved, path-level ones included."""
    out = []
    for raw in [*spec["paths"][path].get("parameters", []), *op.get("parameters", [])]:
        if "$ref" in raw:
            name = raw["$ref"].rsplit("/", 1)[-1]
            raw = spec["components"]["parameters"][name]
        out.append(raw)
    return out


# ------------------------------------------------------------------ validation


def problems(spec: dict[str, Any], methods: dict[str, Any]) -> list[str]:
    """Every way the map and the spec disagree. An empty list means they agree."""
    found: list[str] = []
    clients = methods.get("clients") or {}
    operations = methods.get("operations") or {}
    if not isinstance(clients, dict) or not isinstance(operations, dict):
        return [f"{METHODS.name}: clients and operations must both be mappings"]
    ops = spec_operations(spec)

    for key in clients:
        if key not in CLIENT_ORDER:
            found.append(f"clients: unknown client {key!r}")
    for key in CLIENT_ORDER:
        meta = clients.get(key)
        if not isinstance(meta, dict) or not all(meta.get(f) for f in ("label", "lang", "version", "source")):
            found.append(f"clients: {key!r} needs label, lang, version and source")

    for oid in ops:
        if oid not in operations:
            found.append(f"operation {oid!r} is in the spec but has no entry in {METHODS.name}")
    for oid in operations:
        if oid not in ops:
            found.append(f"{METHODS.name} names operation {oid!r}, which the spec does not define")

    for oid, entry in operations.items():
        if oid not in ops:
            continue
        if not isinstance(entry, dict):
            found.append(f"{oid}: the entry is not a mapping")
            continue
        method, path, op = ops[oid]
        for key in entry:
            if key not in OPERATION_KEYS:
                found.append(f"{oid}: unknown key {key!r}")
        result = entry.get("result")
        if not isinstance(result, str) or not re.fullmatch(r"[a-z][a-z0-9]*(_[a-z0-9]+)*", result):
            found.append(f"{oid}: result must be a snake_case name")
        elif result in RESERVED or _camel(result) in RESERVED:
            found.append(f"{oid}: result {result!r} is a keyword in one of the languages")

        params = entry.get("params") or {}
        if not isinstance(params, dict):
            found.append(f"{oid}: params must be a mapping")
            params = {}
        declared = {p["name"]: p for p in _parameters(spec, path, op)}
        for name, value in params.items():
            if name not in declared:
                found.append(f"{oid}: params names {name!r}, which the operation does not declare")
            elif declared[name].get("in") not in ("path", "query"):
                found.append(f"{oid}: params names {name!r}, a {declared[name].get('in')} parameter. "
                             "The curl sample sends only path and query parameters")
            # bool is an int in Python, and YAML reads yes, no, on and off as booleans.
            if isinstance(value, bool) or not isinstance(value, (str, int)):
                found.append(f"{oid}: params {name!r} must be a string or an integer, not {value!r}")
        for name, p in declared.items():
            if (p.get("in") == "path" or p.get("required")) and name not in params:
                found.append(f"{oid}: params has no value for the required parameter {name!r}")
        body = entry.get("body")
        body_required = bool((op.get("requestBody") or {}).get("required"))
        if body_required and body is None:
            found.append(f"{oid}: the operation needs a request body and the entry has no body")
        if body is not None and "requestBody" not in op:
            found.append(f"{oid}: the entry has a body and the operation takes none")
        if body is not None and not isinstance(body, dict):
            found.append(f"{oid}: body must be a mapping")

        for client in CLIENT_ORDER:
            if client not in entry:
                continue
            value = entry[client]
            if isinstance(value, dict):
                extra = set(value) - ENTRY_KEYS
                if extra:
                    found.append(f"{oid}.{client}: unknown keys {sorted(extra)}")
                call = value.get("call")
                if value.get("returns") not in (None, "error") or (value.get("returns") and client != "go"):
                    found.append(f"{oid}.{client}: returns may only be 'error', and only for go")
            else:
                call = value
            # One line only: a newline would let a map edit put any code into a sample.
            if not isinstance(call, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*\(.*\)", call):
                found.append(f"{oid}.{client}: the call must look like name(arguments) on one line")
            if isinstance(value, dict) and "\n" in str(value.get("print", "")):
                found.append(f"{oid}.{client}: print must be one line")
    return found


# ------------------------------------------------------------------- rendering


def _camel(name: str) -> str:
    first, *rest = name.split("_")
    return first + "".join(part[:1].upper() + part[1:] for part in rest)


def _entry(value: Any) -> tuple[str, str | None, str | None]:
    if isinstance(value, dict):
        return value["call"], value.get("print"), value.get("returns")
    return value, None, None


def _python(call: str, var: str, shown: str | None, _returns: str | None) -> str:
    return (
        "import os\n\n"
        "from livetennisapi import LiveTennisAPI\n\n"
        f'with LiveTennisAPI(api_key=os.environ["{KEY_ENV}"]) as client:\n'
        f"    {var} = client.{call}\n"
        f"    print({shown or var})"
    )


def _js(call: str, var: str, shown: str | None, _returns: str | None) -> str:
    var = _camel(var)
    return (
        "import { LiveTennisAPI } from 'livetennisapi';\n\n"
        f"const client = new LiveTennisAPI({{ apiKey: process.env.{KEY_ENV} }});\n\n"
        f"const {var} = await client.{call};\n"
        f"console.log({shown or var});"
    )


def _go(call: str, var: str, shown: str | None, returns: str | None) -> str:
    var = _camel(var)
    if returns == "error":
        body = (
            f"\tif err := client.{call}; err != nil {{\n"
            "\t\tlog.Fatal(err)\n"
            "\t}\n"
            f"\tfmt.Println({json.dumps(shown or 'done')})"
        )
    else:
        body = (
            f"\t{var}, err := client.{call}\n"
            "\tif err != nil {\n"
            "\t\tlog.Fatal(err)\n"
            "\t}\n"
            f'\tfmt.Printf("%+v\\n", {shown or var})'
        )
    return (
        "package main\n\n"
        "import (\n"
        '\t"context"\n'
        '\t"fmt"\n'
        '\t"log"\n'
        '\t"os"\n\n'
        '\t"github.com/livetennisapi/livetennisapi-go"\n'
        ")\n\n"
        "func main() {\n"
        f'\tclient := livetennisapi.New(os.Getenv("{KEY_ENV}"))\n'
        "\tctx := context.Background()\n\n"
        f"{body}\n"
        "}"
    )


def _php(call: str, var: str, shown: str | None, _returns: str | None) -> str:
    var = "$" + _camel(var)
    return (
        "use LiveTennisApi\\LiveTennisApi;\n\n"
        f"$client = new LiveTennisApi(getenv('{KEY_ENV}'));\n\n"
        f"{var} = $client->{call};\n"
        f"print_r({shown or var});"
    )


def _dotnet(call: str, var: str, shown: str | None, _returns: str | None) -> str:
    var = _camel(var)
    return (
        "using System.Text.Json;\n"
        "using LiveTennisApi;\n\n"
        f'var apiKey = Environment.GetEnvironmentVariable("{KEY_ENV}")!;\n'
        "using var client = new LiveTennisApiClient(apiKey);\n\n"
        f"var {var} = await client.{call};\n"
        f"Console.WriteLine(JsonSerializer.Serialize({shown or var}));"
    )


def _dart(call: str, var: str, shown: str | None, _returns: str | None) -> str:
    var = _camel(var)
    if shown is None:
        # A list call returns a Page, never null. A single read returns a nullable model.
        # Both keep the decoded JSON in `raw`.
        shown = f"{var}.raw" if re.match(r"(list|search)[A-Z]", call) else f"{var}?.raw"
    return (
        "import 'dart:io';\n\n"
        "import 'package:livetennisapi/livetennisapi.dart';\n\n"
        "Future<void> main() async {\n"
        f"  final apiKey = Platform.environment['{KEY_ENV}']!;\n"
        "  final client = LiveTennisApi(apiKey: apiKey);\n"
        "  try {\n"
        f"    final {var} = await client.{call};\n"
        f"    print({shown});\n"
        "  } finally {\n"
        "    client.close();\n"
        "  }\n"
        "}"
    )


def _swift(call: str, var: str, shown: str | None, _returns: str | None) -> str:
    var = _camel(var)
    return (
        "import Foundation\n"
        "import LiveTennisApi\n\n"
        f'let apiKey = ProcessInfo.processInfo.environment["{KEY_ENV}"] ?? ""\n'
        "let client = LiveTennisApiClient(apiKey: apiKey)\n\n"
        f"let {var} = try await client.{call}\n"
        f"print({shown or var})"
    )


def _r(call: str, var: str, shown: str | None, _returns: str | None) -> str:
    # Each R function reads LIVETENNISAPI_KEY by default. The samples pass it as `key` so the reader
    # sees where the key comes from. api_health() takes no key.
    key = f'key <- Sys.getenv("{KEY_ENV}")\n' if re.search(r"\bkey\s*=\s*key\b", call) else ""
    return (
        "library(livetennisapi)\n\n"
        f"{key}"
        f"{var} <- {call}\n"
        f"print({shown or var})"
    )


RENDER = {"python": _python, "js": _js, "go": _go, "php": _php, "dotnet": _dotnet,
          "dart": _dart, "swift": _swift, "r": _r}


def _curl(spec: dict[str, Any], method: str, path: str, op: dict[str, Any], entry: dict[str, Any]) -> str:
    params = entry.get("params") or {}
    declared = {p["name"]: p for p in _parameters(spec, path, op)}
    url_path = path
    query = []
    for name, value in params.items():
        if declared[name].get("in") == "path":
            url_path = url_path.replace("{" + name + "}", quote(str(value), safe=""))
        else:
            query.append((name, value))
    url = spec["servers"][0]["url"] + url_path
    if query:
        url += "?" + urlencode(query, quote_via=quote)

    first = "curl" if method == "get" else f"curl -X {method.upper()}"
    lines = [f'{first} "{url}"']
    # An operation with `security: []` takes no key.
    if op.get("security", spec.get("security")):
        lines.append(f'-H "Authorization: Bearer ${KEY_ENV}"')
    if entry.get("body") is not None:
        lines.append('-H "Content-Type: application/json"')
        # The body sits in single quotes. A quote inside it closes them, so it is written as '\''.
        body = json.dumps(entry["body"], separators=(", ", ": ")).replace("'", "'\\''")
        lines.append(f"-d '{body}'")
    return " \\\n  ".join(lines)


def build_samples(spec: dict[str, Any], methods: dict[str, Any]) -> dict[str, list[dict[str, str]]]:
    """operationId -> its x-codeSamples list. Call problems() first."""
    clients = methods["clients"]
    out = {}
    for oid, (method, path, op) in spec_operations(spec).items():
        entry = methods["operations"][oid]
        samples = [{"lang": "shell", "label": "curl", "source": _curl(spec, method, path, op, entry)}]
        for client in CLIENT_ORDER:
            if client not in entry:
                continue
            call, shown, returns = _entry(entry[client])
            source = RENDER[client](call, entry["result"], shown, returns)
            samples.append({"lang": clients[client]["lang"], "label": clients[client]["label"],
                            "source": source})
        out[oid] = samples
    return out


# --------------------------------------------------------- writing the spec text


def _block(samples: list[dict[str, str]]) -> list[str]:
    lines = [f"{OP_INDENT}{BLOCK_KEY}:"]
    for sample in samples:
        lines.append(f"{OP_INDENT}  - lang: {sample['lang']}")
        lines.append(f"{OP_INDENT}    label: {json.dumps(sample['label'])}")
        lines.append(f"{OP_INDENT}    source: |-")
        for line in sample["source"].split("\n"):
            lines.append(f"{OP_INDENT}      {line}" if line else "")
    return lines


def _in_paths(lines: list[str]) -> list[bool]:
    """For each line, whether it sits inside the top-level `paths:` mapping."""
    flags = []
    inside = False
    for line in lines:
        if line[:1] not in ("", " ", "#"):
            inside = line.rstrip() == "paths:"
            flags.append(False)
            continue
        flags.append(inside)
    return flags


def strip_blocks(text: str) -> str:
    """The spec text with every block this script wrote removed.

    A block is removed only where this script puts one: inside `paths:`, on the
    line right after an operationId line. The same text anywhere else, such as
    an example inside a description, is left alone.
    """
    lines = text.split("\n")
    in_paths = _in_paths(lines)
    out: list[str] = []
    blanks: list[str] = []
    skipping = False
    for line, inside in zip(lines, in_paths):
        if skipping:
            if line == "":
                # A blank line belongs to the block only when the block goes on after it.
                blanks.append(line)
                continue
            if line.startswith(OP_INDENT + " "):
                blanks = []
                continue
            skipping = False
            out.extend(blanks)
            blanks = []
        if (inside and line == f"{OP_INDENT}{BLOCK_KEY}:" and out
                and OPERATION_ID_LINE.match(out[-1])):
            skipping = True
            continue
        out.append(line)
    out.extend(blanks)
    return "\n".join(out)


def render_spec(text: str, samples: dict[str, list[dict[str, str]]]) -> str:
    """Put each operation's samples under its operationId line."""
    out: list[str] = []
    placed = set()
    lines = strip_blocks(text).split("\n")
    for line, inside in zip(lines, _in_paths(lines)):
        out.append(line)
        match = OPERATION_ID_LINE.match(line) if inside else None
        if match and match.group(1) in samples:
            oid = match.group(1)
            if oid in placed:
                raise MapError(f"operationId {oid!r} appears twice in {SPEC.name}")
            out.extend(_block(samples[oid]))
            placed.add(oid)
    missing = sorted(set(samples) - placed)
    if missing:
        raise MapError(f"no operationId line at a six-space indent for: {', '.join(missing)}")
    return "\n".join(out)


def generate(text: str, methods: dict[str, Any]) -> str:
    """The spec text with fresh samples, after checking the map against the spec."""
    spec = yaml.load(text, Loader=SAFE_LOADER)  # noqa: S506
    found = problems(spec, methods)
    if found:
        raise MapError("\n  ".join(["the method map and the spec disagree:", *found]))
    samples = build_samples(spec, methods)
    new_text = render_spec(text, samples)
    # Read the result back. The samples must parse to exactly what was generated,
    # and nothing else in the spec may change.
    reread = yaml.load(new_text, Loader=SAFE_LOADER)  # noqa: S506
    for oid, (_m, _p, op) in spec_operations(reread).items():
        if op.get(BLOCK_KEY) != samples[oid]:
            raise MapError(f"{oid}: the written samples do not read back as generated")
        op.pop(BLOCK_KEY)
    # Compare with the spec as given, minus only the operations' own samples, so a line the
    # strip removed by mistake shows up here.
    original = yaml.load(text, Loader=SAFE_LOADER)  # noqa: S506
    for _oid, (_m, _p, op) in spec_operations(original).items():
        op.pop(BLOCK_KEY, None)
    if reread != original:
        raise MapError("writing the samples changed something else in the spec")
    return new_text


def check(spec_path: Path = SPEC, methods_path: Path = METHODS) -> list[str]:
    """Problems that should fail CI. An empty list means the spec is current."""
    text = spec_path.read_text(encoding="utf-8")
    try:
        new_text = generate(text, load_methods(methods_path))
    except MapError as exc:
        return [str(exc)]
    if new_text != text:
        return [f"the code samples in {spec_path.name} are stale. Run: python scripts/build_code_samples.py"]
    return []


def coverage_table(spec: dict[str, Any], methods: dict[str, Any]) -> str:
    clients = methods["clients"]
    head = "| Operation | " + " | ".join(clients[c]["label"] for c in CLIENT_ORDER) + " |"
    rows = [head, "|---" * (len(CLIENT_ORDER) + 1) + "|"]
    for oid, (method, path, _op) in spec_operations(spec).items():
        entry = methods["operations"].get(oid, {})
        cells = []
        for client in CLIENT_ORDER:
            if client in entry:
                name = _entry(entry[client])[0].split("(", 1)[0]
                cells.append(f"`{name}`")
            else:
                cells.append("no")
        rows.append(f"| `{oid}` {method.upper()} `{path}` | " + " | ".join(cells) + " |")
    return "\n".join(rows)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="fail if the map or the samples are out of step")
    mode.add_argument("--coverage", action="store_true", help="print the coverage table as Markdown")
    args = ap.parse_args()

    if args.coverage:
        print(coverage_table(yaml.load(SPEC.read_text(encoding="utf-8"), Loader=SAFE_LOADER), load_methods()))  # noqa: S506
        return 0
    if args.check:
        found = check()
        for problem in found:
            print(problem)
        if found:
            return 1
        print("code samples are current")
        return 0

    text = SPEC.read_text(encoding="utf-8")
    try:
        new_text = generate(text, load_methods())
    except MapError as exc:
        print(exc)
        return 1
    if new_text != text:
        SPEC.write_text(new_text, encoding="utf-8")
        print(f"wrote the code samples into {SPEC.name}")
    else:
        print("code samples already current")
    return 0


if __name__ == "__main__":
    sys.exit(main())
