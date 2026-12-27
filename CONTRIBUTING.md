# Contributing

## Validate your change

```bash
npx @redocly/cli lint openapi.yaml
```

Redocly rather than Spectral: this is an OpenAPI **3.1** document, and
Spectral's `oas` ruleset crashes on 3.1 nullable type-arrays combined with
`enum` (`type: [integer, "null"], enum: [1, 2, null]`), which this spec uses
throughout.

CI additionally asserts structural invariants the SDKs depend on:

- every authenticated operation documents a `401` (`/health` is exempt — it
  takes no auth)
- every operation has a unique `operationId` — generated clients name their
  methods from it, so renaming one is a **breaking change**
- the `bearerAuth` and `apiKeyHeader` schemes both still exist
- the server URL is unchanged

## Code samples

Every operation in `openapi.yaml` carries an `x-codeSamples` list: a curl
call, then one sample for each official client that has a method for it.
The interactive reference shows them in each operation's language picker.

Do not edit those blocks by hand. They are built from
`code-samples/sdk-methods.yaml`, which names the method and the call of each
client for each `operationId`. After you add an operation, or after a client
release adds a method, update that file and run:

```bash
python scripts/build_code_samples.py              # rewrite the samples in openapi.yaml
python scripts/build_code_samples.py --coverage   # which client covers which operation
python scripts/build_reference.py                 # rebuild the docs
```

Read each method name from the client's source at its released version. A
client with no method for an operation gets no entry, so its sample is left
out. `scripts/build_reference.py --check` fails in CI when an operation has no
entry. It also fails when an entry names an operation the spec does not
define, or when the samples are stale. `python -m unittest scripts/test_build_code_samples.py`
breaks copies of both files and checks that each of those failures is caught.

## Changelog feeds

`docs/changelog.atom` (Atom 1.0) and `docs/changelog.json` (JSON Feed 1.1)
are built from `CHANGELOG.md` together with `docs/changelog.html`, so do not
edit them by hand. Write each entry heading as `## [x.y.z] - YYYY-MM-DD`.
The build stops on any other `## ` line. It also fails when a feed breaks its
format or differs from the page. `python -m unittest scripts/test_changelog_feeds.py`
runs the same checks and breaks copies of both feeds to show each check works.

## Webhook troubleshooting

The troubleshooting section on `docs/push-feed-and-webhooks.html` is written in
`scripts/build_reference.py`, next to `webhook_troubleshooting`. Its numbers and its date
are read from the `POST /webhooks` description and the `Webhook` schema. So are the status
classes that count as success and failure, and the encoding of the HMAC key. The build fails
when the spec stops saying a phrase the section relies on. The phrases are listed in
`WEBHOOK_SPEC_CLAIMS` and `_WEBHOOK_NUMBERS`. Rewrite the copy when that happens, then
rebuild. `python -m unittest scripts/test_webhook_troubleshooting.py` checks the header
names, paths, fields and limits against the spec. It runs both verifier snippets against
signed deliveries, Node only when it is installed.

## Versioning

Changes within `v1` follow "Compatibility within v1" in `openapi.yaml` `info.description`, word for word. A new
value goes only into a vocabulary marked open. A new message type goes only on a channel a client asks for. A
removal is marked deprecated in `CHANGELOG.md` with its stop date, at least 90 days ahead. Removing a field or
changing its type requires `v2`.

Every release bumps `info.version` and adds a heading `## [x.y.z] - YYYY-MM-DD` to `CHANGELOG.md` with the same
version. `scripts/build_reference.py --check` fails when the two differ. Raise `x` when the release adds an
endpoint, a message type or a webhook behaviour, and `y` when only the wording changes.

### Open and closed vocabularies

Every `enum` in the spec carries `x-vocabulary: open` or `x-vocabulary: closed`, on the same schema. The build
fails on an enum with no mark. Closed is kept for the four vocabularies the compatibility statement names: the
fixture `status`, `tier`, the sides `1` and `2`, and `format`. A side is a field such as `server` or `winner`
whose values are `1` and `2`. The build also fails on a closed mark anywhere else, or an open mark on one of the
four. A value added to an open vocabulary goes under "Added" in the changelog and names the field.

### The version each operation and message type arrived in

Every operation carries `x-since`, placed just above its `operationId`. A new operation takes the version of the
release that adds it. A new stream message type gets a row in the root list `x-frames` with its `since` version.
The row also names the `signals` value that turns it on, or null for a frame every subscription receives, and
its schema where it has one. The values for the items before 1.13.105 were read from the changelog: the first release whose entry
announced the item. Where no entry announced it, the value is the version of the first published spec text that
described it. The first spec text, of 2026-07-19, carried the version `1.0`.

### Drift against the repository contract

`scripts/spec_drift.py --repo-spec PATH` compares `openapi.yaml` with the other copy of the contract that the API
is built from. It lists every path, operation, parameter and property found in only one of the two. It also lists
every vocabulary value that one copy adds to a field both define. `--base-spec PATH` compares with an earlier
published spec instead, to list the values a release adds to existing fields. It never edits either file. Run it
before each release and read every line it prints. `python -m unittest scripts/test_spec_drift.py` breaks copies
of a small spec and checks that each kind of difference is reported.

## Reporting a mismatch

If the live API returns something this spec doesn't describe, that's a bug in
the spec. Open an issue with the endpoint, the request, and the raw response.
