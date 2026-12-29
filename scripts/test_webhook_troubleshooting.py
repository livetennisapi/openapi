"""Tests for the webhook troubleshooting section. Run: python -m unittest scripts/test_webhook_troubleshooting.py

The first group checks the committed push-feed-and-webhooks.html: the section and its anchor
exist, the contents list links it, and every header name, path, field and limit in it matches
the spec. The second group runs both verifier snippets against deliveries signed as the spec
describes. The third breaks copies of the spec and checks that the build refuses each one.
The real files are never written.
"""

from __future__ import annotations

import copy
import hashlib
import hmac
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_reference as br  # noqa: E402

PAGE = br.DOCS / "push-feed-and-webhooks.html"
LLMS = br.DOCS / "llms.txt"
SECRET = "5f2c8e0a9b7d4c3e1f6a8b0c2d4e6f8091a3b5c7d9e1f3a5b7c9d1e3f5a7b9c1"
BODY = b'{"type":"score","match_id":4711,"sequence":118,"delivery_id":"dlv_0f3a"}'


def sign_v1(body: bytes, t: int, secret: str = SECRET) -> str:
    """The header as the createWebhook description defines it."""
    digest = hmac.new(secret.encode(), f"{t}.".encode() + body, hashlib.sha256).hexdigest()
    return f"t={t},v1={digest}"


def section_of(page: str) -> str:
    start = page.index(f'<h2 id="{br.WEBHOOK_TS_ID}">')
    return page[start:page.index("</main>", start)]


def text_of(fragment: str) -> str:
    return html.unescape(" ".join(re.sub(r"<[^>]+>", " ", fragment).split()))


class CommittedSectionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.spec = br.load_spec()
        cls.page = PAGE.read_text(encoding="utf-8")
        cls.section = section_of(cls.page)
        cls.prose = re.sub(r"<pre>.*?</pre>", " ", cls.section, flags=re.S)
        cls.text = text_of(cls.section)
        cls.facts = br.webhook_facts(cls.spec)
        cls.post = " ".join(cls.spec["paths"]["/webhooks"]["post"]["description"].split())
        cls.schema = cls.spec["components"]["schemas"]["Webhook"]

    def test_page_is_what_the_build_writes(self) -> None:
        reference = (br.DOCS / "reference.html").read_text(encoding="utf-8")
        pages = br.build_topic_pages(self.spec, reference)
        self.assertEqual(pages["push-feed-and-webhooks"], self.page)

    def test_section_and_anchor_exist_once(self) -> None:
        self.assertEqual(self.page.count(f'id="{br.WEBHOOK_TS_ID}"'), 1)
        self.assertIn(f'<h2 id="{br.WEBHOOK_TS_ID}">{br.WEBHOOK_TS_TITLE}</h2>', self.page)

    def test_contents_links_the_section(self) -> None:
        nav = re.search(r'<nav aria-labelledby="contents-heading">(.*?)</nav>', self.page, re.S)
        self.assertIsNotNone(nav)
        self.assertIn(f'<a href="#{br.WEBHOOK_TS_ID}">{br.WEBHOOK_TS_TITLE}</a>', nav.group(1))
        self.assertIn('<a href="#endpoints">', nav.group(1))
        # The contents list sits before the endpoints, the section after them.
        self.assertLess(self.page.index("contents-heading"), self.page.index('id="endpoints"'))
        self.assertLess(self.page.index('id="createWsToken"'), self.page.index(f'id="{br.WEBHOOK_TS_ID}"'))

    def test_every_entry_has_an_anchor_its_list_links_and_symptom_cause_fix_order(self) -> None:
        entries = br.webhook_troubleshooting(self.spec)
        ids = [i for i, _, _, _ in entries] + ["ts-verifier"]
        self.assertEqual(len(ids), len(set(ids)))
        for i in ids:
            self.assertEqual(self.page.count(f'id="{i}"'), 1, i)
            self.assertIn(f'<li><a href="#{i}">', self.section, i)
        for i, symptom, _, _ in entries:
            block = self.section[self.section.index(f'<h3 id="{i}">'):]
            block = block[:block.index("<h3", 4)]
            # The heading is the symptom, then one Cause paragraph, then one Fix paragraph.
            head = f'<h3 id="{i}">{html.escape(symptom)}</h3>\n<p><strong>Cause.</strong>'
            self.assertTrue(block.startswith(head), i)
            self.assertEqual(block.count("<strong>Cause.</strong>"), 1, i)
            self.assertEqual(block.count("<strong>Fix.</strong>"), 1, i)
            self.assertLess(block.index("<strong>Cause.</strong>"), block.index("<strong>Fix.</strong>"))

    def test_every_in_page_link_resolves(self) -> None:
        ids = set(re.findall(r'id="([^"]+)"', self.page))
        for target in re.findall(r'href="#([^"]+)"', self.section):
            self.assertIn(target, ids, target)

    def test_every_header_name_is_in_the_spec(self) -> None:
        headers = set(re.findall(r"X-LTAPI-[A-Za-z0-9-]+", self.text))
        self.assertTrue({"X-LTAPI-Signature-V1", "X-LTAPI-Signature", "X-LTAPI-Timestamp"} <= headers)
        spec_headers = set(re.findall(r"X-LTAPI-[A-Za-z0-9-]+", self.post))
        self.assertLessEqual(headers, spec_headers)

    def test_every_operation_named_is_in_the_spec(self) -> None:
        named = re.findall(r"\b(GET|POST|PUT|PATCH|DELETE) (/[A-Za-z0-9_{}/-]*)(\?[a-z_]+=)?", self.text)
        self.assertTrue(named)
        for method, path, query in named:
            path = path.rstrip("/") or "/"
            self.assertIn(path, self.spec["paths"], path)
            op = self.spec["paths"][path].get(method.lower())
            self.assertIsNotNone(op, f"{method} {path}")
            if query:
                names = {prm.get("name") for prm in op.get("parameters", []) if prm.get("in") == "query"}
                self.assertIn(query[1:-1], names, f"{method} {path}{query}")

    def test_every_field_and_code_named_is_in_the_spec(self) -> None:
        # Every lower-case identifier in <code> is a field, event, header part or error code the
        # webhook operations, the Webhook schema or the point frame define.
        scope = json.dumps([self.spec["paths"]["/webhooks"], self.schema,
                            self.spec["paths"]["/matches/{matchId}/points"],
                            self.spec["components"]["schemas"]["LivePoint"],
                            self.spec["components"]["schemas"]["PointFrame"]])
        tokens = set(re.findall(r"[A-Za-z0-9_]+", scope))
        for code in re.findall(r"<code>([a-z][a-z0-9_]*)</code>", self.prose):
            self.assertIn(code, tokens, f"{code} is not in the webhook or point schemas")
        self.assertIn("<code>enabled</code> as <code>false</code>", self.prose)
        self.assertIn("its hex is 64 characters", self.text)
        # Named fields are fields of the Webhook schema, and named events are in its enum.
        for field in ("enabled", "last_error", "consecutive_failures", "delivery_id"):
            self.assertIn(f"<code>{field}</code>", self.prose)
        for field in ("enabled", "last_error", "consecutive_failures"):
            self.assertIn(field, self.schema["properties"])
        events = self.schema["properties"]["events"]["items"]["enum"]
        for event in ("score", "break_point", "point", "status"):
            self.assertIn(event, events)
            self.assertIn(f"<code>{event}</code>", self.prose)
        self.assertIn("409 webhook_limit", self.text)

    def test_limits_match_the_spec(self) -> None:
        post = self.post
        p = re.search(r"A webhook pauses once (\d+) or more events in a row", post).group(1)
        span = re.search(r"have failed over at least (\d+) seconds", post).group(1)
        ladder = re.search(r"Pauses last (\d+, \d+, \d+, then \d+) minutes", post).group(1)
        h = re.search(r"disable a webhook only after (\d+) hours", post).group(1)
        r = re.search(r"or after (\d+) answers in a row of", post).group(1)
        w = re.search(r"Reject a `t` more than (\d+) minutes", post).group(1)
        s = re.search(r"~(\d+)s timeout", post).group(1)
        k = re.search(r"Up to (\d+) webhooks per key", post).group(1)
        d = re.search(r"unchanged until (\d{4}-\d{2}-\d{2})", post).group(1)
        self.assertEqual((p, span, ladder, h, r), ("20", "60", "1, 5, 15, then 30", "24", "50"))
        self.assertIn(f"failed {p} or more events in a row over at least {span} seconds, so the "
                      "webhook paused", self.text)
        self.assertIn(f"Pauses last {ladder} minutes", self.text)
        self.assertIn(f"only after {h} hours with no successful delivery, or after {r} answers in a "
                      "row of 401, 403, 404 or 410", self.text)
        self.assertIn(f"more than {w} minutes from your clock", self.text)
        self.assertIn(f"your clock is past t + {w} minutes", self.text)
        self.assertIn(f"~{s}s timeout", self.text)
        self.assertIn(f"already holds {k} webhooks", self.text)
        self.assertIn(f"until {d}", self.text)
        for snippet in ("node", "python"):
            self.assertRegex(br.webhook_snippets(self.spec)[snippet], rf"<= {int(w) * 60}[):]")

    def test_delivery_rules_and_key_encoding_match_the_spec(self) -> None:
        post = self.post
        ok = re.search(r"Any (\dxx) response counts as a successful delivery", post).group(1)
        bad = re.search(r"Redirects are not followed, so a (\dxx) response counts as a failed "
                        r"delivery toward the consecutive-failure count", post).group(1)
        enc = re.search(r"The HMAC key is the secret string's (\S+) bytes", post).group(1)
        self.assertEqual((ok, bad, enc), ("2xx", "3xx", "UTF-8"))
        self.assertIn(f"respond with any {ok}", self.text)
        self.assertIn(f"Any {bad} response counts as a failed delivery, and "
                      f"{self.facts['pause_failures']} or more failed events in a row over at least "
                      f"{self.facts['pause_span']} seconds pause the webhook", self.text)
        self.assertIn(f"the HMAC key is the secret string's {enc} bytes", self.text)
        self.assertIn(f"keyed with your webhook secret's {enc} bytes", self.text)
        # Each rule sits in the entry it belongs to.
        for i, phrase in (("ts-timeout", f"respond with any <code>{ok}</code>"),
                          ("ts-redirect", f"Any <code>{bad}</code> response counts as a failed delivery"),
                          ("ts-raw-body", f"secret string's {enc} bytes")):
            block = self.section[self.section.index(f'<h3 id="{i}">'):]
            self.assertIn(phrase, block[:block.index("<h3", 4)], i)

    def test_every_number_in_the_prose_is_accounted_for(self) -> None:
        f = self.facts
        allowed = {f["pause_failures"], f["pause_span"], f["disable_hours"], f["permanent_run"],
                   *re.findall(r"\d+", f["pause_ladder"]), *re.findall(r"\d+", f["permanent_codes"]),
                   f["window"], f["timeout"], f["max_hooks"],
                   f"{f['timeout']}s", f"{f['window']}-minute", f["success"], f["redirect"],
                   "0", "201", "409", "301", "302", "303", "307", "308", "1000", "32", "64", f["legacy_from"], f["legacy_until"]}
        # The key encoding is a name, not a number: drop it so its 8 is not counted.
        prose = text_of(self.prose).replace(f["key_encoding"], "")
        for number in re.findall(r"\b\d[\w:-]*", prose):
            self.assertTrue(number in allowed or number == "0-9a-fA-F", number)

    def test_llms_txt_lists_the_section_and_its_entries(self) -> None:
        llms = LLMS.read_text(encoding="utf-8")
        url = f"{br.DOCS_URL}/push-feed-and-webhooks.html"
        self.assertIn(f"{url}#{br.WEBHOOK_TS_ID}", llms)
        for i, symptom, _, _ in br.webhook_troubleshooting(self.spec):
            self.assertIn(f"- {symptom}: {url}#{i}", llms)


class SnippetTest(unittest.TestCase):
    """Both verifiers accept a delivery signed as the spec says and refuse each fault."""

    NOW = 1_790_000_000

    @classmethod
    def setUpClass(cls) -> None:
        spec = br.load_spec()
        snippets = br.webhook_snippets(spec)
        cls.W = int(br.webhook_facts(spec)["window"]) * 60
        namespace: dict = {}
        # dont_inherit: compile the snippet as a reader's own file would be, without this
        # module's `from __future__ import annotations`.
        exec(compile(snippets["python"], "verify_v1", "exec", dont_inherit=True), namespace)  # noqa: S102
        cls.verify = staticmethod(namespace["verify_v1"])
        cls.node_source = snippets["node"]

    def cases(self) -> list[tuple[str, bytes, str | None, bool]]:
        good = sign_v1(BODY, self.NOW)
        other = sign_v1(BODY, self.NOW, "another-secret").split(",")[1]
        reparsed = json.dumps(json.loads(BODY)).encode()  # ", " and ": " separators
        return [
            ("signed as the spec says", BODY, good, True),
            ("a second v1 value, one matches", BODY, f"t={self.NOW},{other},{good.split(',')[1]}", True),
            ("upper-case hex", BODY, good.upper().replace("T=", "t=").replace("V1=", "v1="), True),
            ("a body serialised again", reparsed, good, False),
            ("no header: never fall back", BODY, None, False),
            ("t outside the window", BODY, sign_v1(BODY, self.NOW - self.W - 1), False),
            ("t just inside the window", BODY, sign_v1(BODY, self.NOW - self.W), True),
            ("t in milliseconds", BODY, sign_v1(BODY, self.NOW * 1000), False),
            ("t re-stamped, signature kept", BODY, f"t={self.NOW},{sign_v1(BODY, self.NOW - 900).split(',')[1]}", False),
            ("hex one character short", BODY, good[:-1], False),
            ("hex with a non-hex character", BODY, good[:-1] + "g", False),
            ("hex with a non-ASCII character", BODY, good[:-1] + "é", False),
            ("odd garbage", BODY, "t=,v1=,=,", False),
            ("t not a number", BODY, "t=12a," + good.split(",")[1], False),
            ("t in non-ASCII digits", BODY, "t=١٢," + good.split(",")[1], False),
            ("t of 5,000 digits", BODY, "t=" + "9" * 5000 + "," + good.split(",")[1], False),
            ("t with leading zeros past 12 digits", BODY, f"t=000{self.NOW}," + good.split(",")[1], False),
            ("a second t after the signed one", BODY, f"{good},t={self.NOW + 1}", False),
            ("a second t before the signed one", BODY, f"t={self.NOW + 1},{good}", False),
            ("spaces around the separators", BODY, good.replace("=", " = ").replace(",", ", "), False),
            ("a bare t part after the signed one", BODY, f"{good},t", True),
            ("U+0085 before the digits", BODY, good.replace("t=", "t=\u0085"), False),
            ("empty parts", BODY, f",,{good},,", True),
            ("signed exactly at the window edge", BODY, sign_v1(BODY, self.NOW + self.W), True),
        ]

    def test_python_verifier(self) -> None:
        for name, body, header, want in self.cases():
            with self.subTest(name):
                self.assertIs(self.verify(body, header, SECRET, now=self.NOW), want)
        good = sign_v1(BODY, self.NOW - 3600)
        for name, body, now in (("no body at all", None, self.NOW - 3600),
                                ("a parsed body", json.loads(BODY), self.NOW - 3600),
                                ("a body as text", BODY.decode(), self.NOW - 3600),
                                ("a clock that is NaN", BODY, float("nan"))):
            with self.subTest(name):
                self.assertIs(self.verify(body, good, SECRET, now=now), False)

    def test_python_verifier_keys_with_the_secret_utf8_bytes(self) -> None:
        secret = "s\u00e9cret-\u2603"
        utf8 = sign_v1(BODY, self.NOW, secret)
        utf16 = hmac.new(secret.encode("utf-16-le"), f"{self.NOW}.".encode() + BODY, hashlib.sha256)
        self.assertIs(self.verify(BODY, utf8, secret, now=self.NOW), True)
        self.assertIs(self.verify(BODY, f"t={self.NOW},v1={utf16.hexdigest()}", secret, now=self.NOW), False)

    def test_node_verifier_keys_with_the_secret_utf8_bytes(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node is not installed, so the Node verifier was not run")
        secret = "s\u00e9cret-\u2603"
        headers = [sign_v1(BODY, self.NOW, secret),
                   f"t={self.NOW},v1=" + hmac.new(secret.encode("utf-16-le"), f"{self.NOW}.".encode() + BODY,
                                                  hashlib.sha256).hexdigest()]
        runner = (
            "import { verifyV1 } from './verify.mjs';\n"
            "const { headers, now, body } = JSON.parse((await import('node:fs')).readFileSync(0, 'utf8'));\n"
            "console.log(JSON.stringify(headers.map((h) =>"
            " verifyV1(Buffer.from(body), h, process.env.LTAPI_TEST_SECRET, now))));\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "verify.mjs").write_text(self.node_source, encoding="utf-8")
            run = subprocess.run(
                [node, "--input-type=module", "-e", runner],
                input=json.dumps({"headers": headers, "now": self.NOW, "body": BODY.decode()}),
                cwd=tmp, env={**os.environ, "LTAPI_TEST_SECRET": secret},
                capture_output=True, text=True, timeout=60,
            )
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout), [True, False])

    def test_node_verifier(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node is not installed, so the Node verifier was not run")
        cases = [(n, b.decode("latin-1"), h, w) for n, b, h, w in self.cases()]
        cases.append(("no body at all", None, sign_v1(BODY, self.NOW), False))
        nan_case = sign_v1(BODY, self.NOW - 3600)
        # Only the snippet goes to disk. The test secret and the cases reach node through the
        # environment and stdin, so no file holds a secret, even a test one.
        runner = (
            "import { verifyV1 } from './verify.mjs';\n"
            "const { cases, now, nanCase, body } = JSON.parse(require_stdin());\n"
            "const secret = process.env.LTAPI_TEST_SECRET;\n"
            "const out = cases.map(([name, b, header]) =>"
            " [name, verifyV1(b === null ? undefined : Buffer.from(b, 'latin1'), header, secret, now)]);\n"
            "out.push(['a clock that is NaN', verifyV1(Buffer.from(body), nanCase, secret, NaN)]);\n"
            "console.log(JSON.stringify(out));\n"
        ).replace("require_stdin()", "(await import('node:fs')).readFileSync(0, 'utf8')")
        payload = json.dumps({"cases": cases, "now": self.NOW, "nanCase": nan_case, "body": BODY.decode()})
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "verify.mjs").write_text(self.node_source, encoding="utf-8")
            run = subprocess.run(
                [node, "--input-type=module", "-e", runner], input=payload, cwd=tmp,
                env={**os.environ, "LTAPI_TEST_SECRET": SECRET},
                capture_output=True, text=True, timeout=60,
            )
        self.assertEqual(run.returncode, 0, run.stderr)
        got = dict(json.loads(run.stdout))
        for name, _, _, want in cases:
            with self.subTest(name):
                self.assertIs(got[name], want)
        self.assertIs(got["a clock that is NaN"], False)


class DriftTest(unittest.TestCase):
    """A spec that stops saying what the section relies on fails the build."""

    def setUp(self) -> None:
        self.spec = copy.deepcopy(br.load_spec())
        self.post = self.spec["paths"]["/webhooks"]["post"]

    def edit(self, old: str, new: str) -> None:
        self.assertIn(old, self.post["description"])
        self.post["description"] = self.post["description"].replace(old, new)

    def refused(self) -> None:
        with self.assertRaises(SystemExit):
            br.webhook_troubleshooting_html(self.spec)

    def enabled_edit(self, old: str, new: str) -> None:
        enabled = self.spec["components"]["schemas"]["Webhook"]["properties"]["enabled"]
        self.assertIn(old, enabled["description"])
        enabled["description"] = enabled["description"].replace(old, new)

    def test_untouched_spec_builds(self) -> None:
        f = br.webhook_facts(self.spec)
        out = text_of(br.webhook_troubleshooting_html(self.spec))
        self.assertIn(f"failed {f['pause_failures']} or more events in a row over at least "
                      f"{f['pause_span']} seconds, so the webhook paused", out)

    def test_disable_hours_changed_in_one_place(self) -> None:
        self.edit("only after 24 hours", "only after 48 hours")
        self.refused()

    def test_permanent_run_changed_in_one_place(self) -> None:
        self.enabled_edit("after 50 answers in a row", "after 40 answers in a row")
        self.refused()

    def test_permanent_codes_changed_in_one_place(self) -> None:
        self.edit("of 401, 403, 404 or 410", "of 401, 404 or 410")
        self.refused()

    def test_disable_hours_changed_in_both_places_moves_the_page(self) -> None:
        self.edit("only after 24 hours", "only after 48 hours")
        self.enabled_edit("only after 24 hours", "only after 48 hours")
        out = text_of(br.webhook_troubleshooting_html(self.spec))
        self.assertIn("only after 48 hours with no successful delivery", out)
        self.assertNotRegex(out, r"\b24\b")

    def test_pause_count_changed_moves_the_page(self) -> None:
        self.edit("pauses once 20 or more events", "pauses once 30 or more events")
        out = text_of(br.webhook_troubleshooting_html(self.spec))
        self.assertIn("failed 30 or more events in a row", out)
        self.assertNotRegex(out, r"\b20\b")

    def test_pause_rule_dropped(self) -> None:
        self.edit("Pauses last 1, 5, 15, then 30 minutes.", "")
        self.refused()

    def test_paused_state_claim_dropped(self) -> None:
        self.edit("a paused webhook keeps `enabled` true", "a paused webhook reads `enabled` false")
        self.refused()

    def test_window_changed_moves_the_snippets(self) -> None:
        self.edit("more than 5 minutes", "more than 2 minutes")
        self.edit("`t` + 5 minutes", "`t` + 2 minutes")
        snippets = br.webhook_snippets(self.spec)
        self.assertIn("<= 120)", snippets["node"])
        self.assertIn("<= 120:", snippets["python"])

    def test_windows_that_disagree(self) -> None:
        self.edit("more than 5 minutes", "more than 2 minutes")
        self.refused()

    def test_header_renamed(self) -> None:
        self.edit("Verify the `X-LTAPI-Signature-V1` header", "Verify the `X-LTAPI-Sig` header")
        self.refused()

    def test_fallback_rule_dropped(self) -> None:
        self.edit("never fall back to the old header", "fall back when you like")
        self.refused()

    def test_timeout_reworded(self) -> None:
        self.edit("~3s timeout", "~5s timeout")
        self.assertIn("~5s timeout", br.webhook_troubleshooting_html(self.spec))

    def test_success_rule_dropped(self) -> None:
        self.edit("Any 2xx response counts as a successful delivery",
                  "A 200 response counts as a successful delivery")
        self.refused()

    def test_redirect_failure_rule_dropped(self) -> None:
        self.edit("so a 3xx response counts as a failed delivery", "so a 3xx response is ignored")
        self.refused()

    def test_redirect_failure_no_longer_counted(self) -> None:
        self.edit("toward the consecutive-failure count", "that is not counted")
        self.refused()

    def test_key_encoding_changed(self) -> None:
        self.edit("the secret string's UTF-8 bytes", "the secret string's UTF-16 bytes")
        self.refused()

    def test_key_encoding_dropped(self) -> None:
        self.edit("The HMAC key is the secret string's UTF-8 bytes. ", "")
        self.refused()

    def test_redirects_followed(self) -> None:
        self.edit("redirects disabled", "redirects followed")
        self.refused()

    def test_events_default_changed(self) -> None:
        body = self.post["requestBody"]["content"]["application/json"]["schema"]["properties"]
        body["events"]["default"] = ["score", "point"]
        self.refused()

    def test_update_operation_added(self) -> None:
        self.spec["paths"]["/webhooks/{webhookId}"]["patch"] = {"responses": {}}
        self.refused()

    def test_event_added(self) -> None:
        body = self.post["requestBody"]["content"]["application/json"]["schema"]["properties"]
        body["events"]["items"]["enum"].append("stoppages")
        self.refused()

    def test_schema_field_renamed(self) -> None:
        props = self.spec["components"]["schemas"]["Webhook"]["properties"]
        props["last_error_code"] = props.pop("last_error")
        self.refused()

    def test_secret_no_longer_on_201(self) -> None:
        self.post["responses"]["200"] = self.post["responses"].pop("201")
        self.refused()

    def test_tier_changed(self) -> None:
        self.post["summary"] = self.post["summary"].replace("(ULTRA", "(PRO")
        self.refused()

    def test_after_seq_dropped(self) -> None:
        op = self.spec["paths"]["/matches/{matchId}/points"]["get"]
        op["parameters"] = [prm for prm in op["parameters"] if prm.get("name") != "after_seq"]
        self.refused()

    def test_seq_no_longer_per_match(self) -> None:
        point = self.spec["components"]["schemas"]["LivePoint"]
        point["description"] = point["description"].replace("`seq` is per-match", "`seq` is global")
        self.refused()

    def test_limit_changed_in_one_place(self) -> None:
        self.edit("Up to 3 webhooks per key", "Up to 4 webhooks per key")
        self.refused()

    def test_after_seq_moved_to_a_header(self) -> None:
        op = self.spec["paths"]["/matches/{matchId}/points"]["get"]
        for prm in op["parameters"]:
            if prm.get("name") == "after_seq":
                prm["in"] = "header"
        self.refused()

    def test_reconstruction_rule_dropped(self) -> None:
        op = self.spec["paths"]["/matches/{matchId}/points"]["get"]
        op["description"] = op["description"].replace("re-read from", "resume from")
        self.refused()

    def test_schema_field_removed(self) -> None:
        del self.spec["components"]["schemas"]["Webhook"]["properties"]["consecutive_failures"]
        self.refused()


if __name__ == "__main__":
    unittest.main()
