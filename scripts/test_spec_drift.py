"""Tests for scripts/spec_drift.py.

Run: python -m unittest scripts/test_spec_drift.py

Each test breaks a copy of one small spec in a single way and checks that the drift report names
that difference, and only that one. The real openapi.yaml is read once, to check that the script
runs on it and that the compatibility statement it looks for is there.
"""

from __future__ import annotations

import contextlib
import copy
import io
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spec_drift as sd  # noqa: E402

STATEMENT = " ".join(sd.KEY_SENTENCES)

SMALL = {
    "openapi": "3.1.0",
    "info": {"title": "t", "version": "1.0.0", "description": f"Intro.\n\n{STATEMENT}\n"},
    "paths": {
        "/matches": {"get": {
            "parameters": [
                {"name": "status", "in": "query", "schema": {
                    "type": "string", "enum": ["live", "upcoming"], "x-vocabulary": "open"}},
                {"$ref": "#/components/parameters/tour"},
            ],
            "responses": {"200": {"description": "ok", "content": {"application/json": {"schema": {
                "type": "object", "properties": {
                    "data": {"type": "array", "items": {"$ref": "#/components/schemas/Match"}},
                    "meta": {"type": "object", "properties": {"count": {"type": "integer"}}},
                }}}}}},
        }},
        "/matches/{matchId}": {"get": {
            "parameters": [{"name": "matchId", "in": "path", "required": True, "schema": {"type": "integer"}}],
            "responses": {"200": {"description": "ok", "content": {"application/json": {
                "schema": {"$ref": "#/components/schemas/Match"}}}}},
        }},
        "/live": {"get": {"responses": {"200": {"description": "ok", "content": {"application/json": {
            "schema": {"$ref": "#/components/schemas/Slate"}}}}}}},
    },
    "components": {
        "parameters": {"tour": {"name": "tour", "in": "query", "schema": {
            "type": "string", "enum": ["atp", "wta"], "x-vocabulary": "open"}}},
        "schemas": {
            "Match": {"type": "object", "properties": {
                "id": {"type": "integer"},
                "outcome": {"type": ["string", "null"], "enum": ["completed", "retired", None]},
                "score": {"type": "object", "properties": {"sets": {"type": "array"}}},
            }},
            "Slate": {"type": "object", "properties": {"count": {"type": "integer"}}},
        },
    },
}


def run(ours: dict, other: dict, *, base: bool = False) -> list[dict[str, str]]:
    return sd.compare(copy.deepcopy(ours), copy.deepcopy(other), base=base)


class CompareTest(unittest.TestCase):
    def assertOnly(self, found: list[dict[str, str]], kind: str, where_part: str) -> None:
        self.assertEqual(len(found), 1, found)
        self.assertEqual(found[0]["kind"], kind, found)
        self.assertIn(where_part, found[0]["where"], found)

    def test_identical_copies_report_nothing(self) -> None:
        self.assertEqual(run(SMALL, SMALL), [])

    def test_a_path_only_in_the_repo_spec(self) -> None:
        repo = copy.deepcopy(SMALL)
        repo["paths"]["/players"] = {"get": {"responses": {}}}
        self.assertOnly(run(SMALL, repo), "path", "/players")

    def test_the_board_paths_and_their_schemas_are_allowed(self) -> None:
        repo = copy.deepcopy(SMALL)
        repo["components"]["schemas"]["WindowMatch"] = {"type": "object", "properties": {"x": {}}}
        for p in sd.ALLOWED_ONLY_IN_REPO:
            repo["paths"][p] = {"get": {"responses": {"200": {"description": "ok", "content": {
                "application/json": {"schema": {"$ref": "#/components/schemas/WindowMatch"}}}}}}}
        self.assertEqual(run(SMALL, repo), [])

    def test_a_renamed_path_parameter_is_the_same_path(self) -> None:
        repo = copy.deepcopy(SMALL)
        item = repo["paths"].pop("/matches/{matchId}")
        repo["paths"]["/matches/{match_id}"] = item
        item["get"]["parameters"][0]["name"] = "match_id"
        found = run(SMALL, repo)
        # One path and one operation. Only the parameter's own name differs.
        self.assertEqual(sorted((f["kind"], f["where"]) for f in found), [
            ("parameter", "GET /matches/{} path:matchId"), ("parameter", "GET /matches/{} path:match_id")])

    def test_an_operation_only_in_one_copy(self) -> None:
        repo = copy.deepcopy(SMALL)
        repo["paths"]["/matches"]["post"] = {"responses": {}}
        self.assertOnly(run(SMALL, repo), "operation", "POST /matches")

    def test_a_parameter_only_in_this_spec(self) -> None:
        ours = copy.deepcopy(SMALL)
        ours["paths"]["/matches"]["get"]["parameters"].append({"name": "tier", "in": "query"})
        self.assertOnly(run(ours, SMALL), "parameter", "query:tier")

    def test_a_required_flag_that_differs(self) -> None:
        repo = copy.deepcopy(SMALL)
        repo["paths"]["/matches"]["get"]["parameters"][0]["required"] = True
        self.assertOnly(run(SMALL, repo), "parameter", "query:status")

    def test_a_property_only_in_the_repo_spec(self) -> None:
        repo = copy.deepcopy(SMALL)
        repo["components"]["schemas"]["Match"]["properties"]["tier"] = {"type": "string"}
        self.assertOnly(run(SMALL, repo), "property", "Match.tier")

    def test_a_nested_property_and_a_response_property(self) -> None:
        repo = copy.deepcopy(SMALL)
        repo["components"]["schemas"]["Match"]["properties"]["score"]["properties"]["games"] = {}
        found = run(SMALL, repo)
        self.assertOnly(found, "property", "Match.score.games")
        repo = copy.deepcopy(SMALL)
        schema = repo["paths"]["/matches"]["get"]["responses"]["200"]["content"]["application/json"]["schema"]
        schema["properties"]["meta"]["properties"]["has_more"] = {"type": "boolean"}
        self.assertOnly(run(SMALL, repo), "property", "GET /matches 200.meta.has_more")

    def test_an_inline_response_equals_the_same_named_component(self) -> None:
        ours = copy.deepcopy(SMALL)
        ours["paths"]["/live"]["get"]["responses"]["200"]["content"]["application/json"]["schema"] = {
            "type": "object", "properties": {"count": {"type": "integer"}}}
        del ours["components"]["schemas"]["Slate"]
        found = run(ours, SMALL)
        # The shape is the same. Only the named component is missing here.
        self.assertEqual([(f["kind"], f["where"]) for f in found], [("schema", "Slate")])

    def test_an_enum_value_the_repo_spec_adds(self) -> None:
        repo = copy.deepcopy(SMALL)
        repo["components"]["schemas"]["Match"]["properties"]["outcome"]["enum"].insert(2, "abandoned")
        found = run(SMALL, repo)
        self.assertOnly(found, "enum", "Match.outcome")
        self.assertIn("abandoned", found[0]["detail"])

    def test_an_enum_value_on_a_parameter_reached_through_a_ref(self) -> None:
        repo = copy.deepcopy(SMALL)
        repo["components"]["parameters"]["tour"]["schema"]["enum"].append("itf")
        found = run(SMALL, repo)
        self.assertOnly(found, "enum", "query:tour")
        self.assertIn("itf", found[0]["detail"])

    def test_an_enum_in_one_copy_only(self) -> None:
        repo = copy.deepcopy(SMALL)
        repo["components"]["schemas"]["Slate"]["properties"]["count"]["enum"] = [1, 2]
        self.assertOnly(run(SMALL, repo), "enum", "Slate.count")

    def test_a_missing_compatibility_sentence(self) -> None:
        repo = copy.deepcopy(SMALL)
        repo["info"]["description"] = repo["info"]["description"].replace(sd.KEY_SENTENCES[5], "")
        found = run(SMALL, repo)
        self.assertOnly(found, "statement", "the repo spec")


class BaseModeTest(unittest.TestCase):
    def test_a_value_added_since_the_earlier_release(self) -> None:
        ours = copy.deepcopy(SMALL)
        ours["components"]["schemas"]["Match"]["properties"]["outcome"]["enum"].insert(2, "unresolved")
        found = run(ours, SMALL, base=True)
        self.assertEqual(len(found), 1, found)
        self.assertEqual(found[0]["kind"], "enum")
        self.assertIn("values added since an earlier release: unresolved", found[0]["detail"])

    def test_a_new_operation_is_not_a_finding_but_a_removed_property_is(self) -> None:
        ours = copy.deepcopy(SMALL)
        ours["paths"]["/players"] = {"get": {"responses": {}}}
        self.assertEqual(run(ours, SMALL, base=True), [])
        del ours["components"]["schemas"]["Match"]["properties"]["id"]
        found = run(ours, SMALL, base=True)
        self.assertEqual([(f["kind"], f["where"]) for f in found], [("removed", "Match.id")])

    def test_a_parameter_that_became_required(self) -> None:
        ours = copy.deepcopy(SMALL)
        ours["paths"]["/matches"]["get"]["parameters"][0]["required"] = True
        found = run(ours, SMALL, base=True)
        self.assertEqual([f["kind"] for f in found], ["required"])


class MainTest(unittest.TestCase):
    def _write(self, folder: str, name: str, doc: dict) -> Path:
        path = Path(folder) / name
        path.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
        return path

    def test_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            same = self._write(tmp, "a.yaml", SMALL)
            repo = copy.deepcopy(SMALL)
            repo["paths"]["/players"] = {"get": {"responses": {}}}
            differs = self._write(tmp, "b.yaml", repo)
            broken = Path(tmp) / "c.yaml"
            broken.write_text("just: text\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(sd.main(["--spec", str(same), "--repo-spec", str(same)]), 0)
                self.assertEqual(sd.main(["--spec", str(same), "--repo-spec", str(differs)]), 1)
                self.assertEqual(sd.main(["--spec", str(same), "--repo-spec", str(broken)]), 2)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                sd.main(["--spec", str(same), "--repo-spec", str(differs), "--json"])
            self.assertIn('"where": "/players"', out.getvalue())

    def test_the_published_spec_holds_the_statement(self) -> None:
        spec = sd.load(sd.SPEC)
        text = sd._norm(spec["info"]["description"])
        for sentence in sd.KEY_SENTENCES:
            self.assertIn(sentence, text)
        # Against itself the published spec reports nothing, so every finding against the repo
        # spec is a real difference between the two.
        self.assertEqual(sd.compare(spec, copy.deepcopy(spec)), [])


if __name__ == "__main__":
    unittest.main()
