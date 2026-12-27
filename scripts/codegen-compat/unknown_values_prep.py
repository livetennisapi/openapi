"""Write the specs and responses for unknown_values.sh. Nothing here changes the API.

    python3 unknown_values_prep.py SPEC.json FIXTURES.json SMOKE.java OUT_DIR

Specs, all generated from the published docs/openapi.json:
  spec-S.json      the spec as published
  spec-Snn.json    S with Fixture.round_code a non-nullable string enum. That is the shape of
                   RankingRecord.system, so one smoke route covers both kinds of enum
  spec-Splus.json  S with one new value, R256, in Fixture.round_code
  spec-Sopen.json  S with every enum marked x-vocabulary: open written as a plain value, the
                   copy a generator that rejects unknown values can be given instead
Responses, from the recorded fixtures page:
  resp-base.json     the page as recorded
  resp-known.json    every row carries round_code QF, a listed value
  resp-unknown.json  every row carries round_code R256, a value S does not list
Smoke.java          the Java smoke call with the arity GET /fixtures has in SPEC
"""
from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path


def relax(node: object) -> int:
    count = 0
    if isinstance(node, dict):
        if node.get("x-vocabulary") == "open" and "enum" in node:
            del node["enum"]
            count += 1
        for value in node.values():
            count += relax(value)
    elif isinstance(node, list):
        for value in node:
            count += relax(value)
    return count


def main(spec_path: str, fixtures_path: str, smoke_path: str, out_dir: str) -> None:
    out = Path(out_dir)
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    rc = spec["components"]["schemas"]["Fixture"]["properties"]["round_code"]
    if None not in rc["enum"] or rc.get("x-vocabulary") != "open":
        raise SystemExit("Fixture.round_code is no longer a nullable open enum: choose another field")
    (out / "spec-S.json").write_text(json.dumps(spec))

    nn = copy.deepcopy(spec)
    field = nn["components"]["schemas"]["Fixture"]["properties"]["round_code"]
    field["type"] = "string"
    field["enum"] = [v for v in field["enum"] if v is not None]
    (out / "spec-Snn.json").write_text(json.dumps(nn))

    plus = copy.deepcopy(spec)
    values = plus["components"]["schemas"]["Fixture"]["properties"]["round_code"]["enum"]
    values.insert(values.index(None), "R256")
    (out / "spec-Splus.json").write_text(json.dumps(plus))

    opened = copy.deepcopy(spec)
    relaxed = relax(opened)
    (out / "spec-Sopen.json").write_text(json.dumps(opened))

    page = json.loads(Path(fixtures_path).read_text(encoding="utf-8"))
    (out / "resp-base.json").write_text(json.dumps(page))
    for name, value in (("known", "QF"), ("unknown", "R256")):
        variant = copy.deepcopy(page)
        for row in variant["data"]:
            row["round_code"] = value
        (out / f"resp-{name}.json").write_text(json.dumps(variant))

    def deref(prm: dict) -> dict:
        if "$ref" not in prm:
            return prm
        node = spec
        for part in prm["$ref"][2:].split("/"):
            node = node[part]
        return node

    names = [deref(p)["name"] for p in spec["paths"]["/fixtures"]["get"]["parameters"]]
    args = ", ".join("3" if n == "limit" else "null" for n in names)
    java = Path(smoke_path).read_text(encoding="utf-8")
    java, n = re.subn(r"listFixtures\([^)]*\)", f"listFixtures({args})", java)
    if n != 1:
        raise SystemExit("Smoke.java has no single listFixtures call")
    (out / "Smoke.java").write_text(java)
    print(f"prep: 4 specs, 3 responses, {relaxed} open enums relaxed, /fixtures takes {len(names)} parameters")


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
