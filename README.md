<div align="center">

<img src="https://raw.githubusercontent.com/livetennisapi/.github/main/profile/banner.jpg" alt="Live Tennis API" width="640">

# OpenAPI Specification

The machine-readable contract for **[Live Tennis API](https://livetennisapi.com)** — real-time
tennis scores, players, rankings, match-winner market prices and model win-probability
over REST and WebSocket, across ATP, WTA, Challenger, ITF and juniors.

[![lint](https://github.com/livetennisapi/openapi/actions/workflows/lint.yml/badge.svg)](https://github.com/livetennisapi/openapi/actions/workflows/lint.yml)
[![pages](https://github.com/livetennisapi/openapi/actions/workflows/pages.yml/badge.svg)](https://github.com/livetennisapi/openapi/actions/workflows/pages.yml)
[![clients](https://github.com/livetennisapi/openapi/actions/workflows/clients.yml/badge.svg)](https://github.com/livetennisapi/openapi/actions/workflows/clients.yml)
[![licence: MIT](https://img.shields.io/badge/licence-MIT-green.svg)](LICENSE)

[**Documentation**](https://docs.livetennisapi.com) · [**Website**](https://livetennisapi.com) · [**Get a free key**](https://livetennisapi.com/subscribe/free) · [**Pricing**](https://livetennisapi.com/#pricing) · [**Discord**](https://discord.gg/f8WUZHgDm6)

</div>

---

## What's here

| File | Purpose |
|---|---|
| [`openapi.yaml`](openapi.yaml) | The specification in OpenAPI 3.1.0: 53 operations (52 paths), 83 schemas |
| [`docs/`](docs/) | Rendered reference, published to <https://docs.livetennisapi.com> |
| [`code-samples/sdk-methods.yaml`](code-samples/sdk-methods.yaml) | The method each official client calls for each operation. The code samples in the spec are built from it |
| [`scripts/spec_drift.py`](scripts/spec_drift.py) | Compares this spec with another copy of the contract and reports what only one of them holds |

The spec is the **source of truth** for our official SDKs. If the spec and an SDK disagree,
the spec is right and the SDK has a bug.

## Use it

Point any OpenAPI-compatible tool at the raw file:

```
https://raw.githubusercontent.com/livetennisapi/openapi/main/openapi.yaml
```

Generate a client in your language of choice:

```bash
# openapi-generator
openapi-generator generate \
  -i https://raw.githubusercontent.com/livetennisapi/openapi/main/openapi.yaml \
  -g go -o ./livetennis-go \
  --name-mappings has_analysis=HasAnalysisFlag,has_market=HasMarketFlag
```

The `--name-mappings` flag keeps two field names from clashing with generated Go methods.
[results/codegen-compat.md](results/codegen-compat.md) lists which generators work with
this spec as published, the fix each one needs and the versions tested.

**Unknown values.** An open vocabulary can gain a value within `v1`, and some generated clients refuse a value their enum does not list. In our run of 27 December 2026 the Python and C# clients of openapi-generator refused one. Its Java client did so on a non-nullable field. Generate those clients from a copy in which every open enum is a plain value:

```bash
curl -s https://docs.livetennisapi.com/openapi.json \
  | jq 'walk(if type == "object" and .["x-vocabulary"] == "open" then del(.enum) else . end)' \
  > openapi.open.json
```

The closed vocabularies keep their enums. [results/codegen-compat.md](results/codegen-compat.md#unknown-values-27-december-2026) has the run.

Or import the spec into Postman, Insomnia, Bruno, Hoppscotch, or Scalar directly.

> **Prefer an official SDK?** They handle auth, retries, pagination, tier errors and the
> WebSocket feed for you. See the [organisation profile](https://github.com/livetennisapi)
> for the current list.

## Quick reference

**Base URL** — `https://api.livetennisapi.com/api/public/v1`

**Auth** — `Authorization: Bearer` is preferred; the `X-API-Key` header also works,
and the WebSocket feed additionally accepts `?token=` for header-less clients:

```
Authorization: Bearer twjp_…
X-API-Key: twjp_…
```

**Tiers** — FREE (live & upcoming matches, scores, players, fixtures, tournaments,
your own usage stats — self-serve, no card:
<https://livetennisapi.com/subscribe/free>) · BASIC (+ history in two halves: the
point-by-point tape (2023→now) and the results archive (1967–2022) with `/h2h` and
career aggregates) · PRO (the BASIC data at 10,000 calls a day) · ULTRA (+ events,
market prices, bulk packages, the rankings listing, per-player W/L records, the men's
doubles results of 2000 to 2020, analysis, model fields, in-play statistics
and their per-player sums, live per-point
events (`/matches/{matchId}/points` + the WebSocket `point` frames, where a
point-level feed covers the match), per-player as-of
rankings, rally construction, shot-level charting, the reconstructed 2013–2022
archive tape — which **any** active History plan, Starter included, also opens —
WebSocket + the `/ws-token` push feed, webhooks).
Calling above your tier returns `403 {"error":"upgrade_required"}`.
Events, market prices, bulk packages, the rankings listing and the W/L records moved
from PRO to ULTRA on 30 December 2026. A PRO subscription that was active at that change
keeps them while it runs.
When a paid plan ends — at the period end after a cancellation, or when a renewal
goes unpaid — the **same key drops back to FREE automatically**: nothing is
re-issued, free endpoints keep answering at the free limits, paid ones return
`403 upgrade_required` from that moment. Subscribing again lifts the same key.

**Quotas**

| Tier | Requests/min | Requests/day |
|---|---|---|
| FREE | 30 | 100 |
| BASIC | 60 | 1,000 |
| PRO | 300 | 10,000 |
| ULTRA | 600 | 500,000 |

On a FREE key (100/day), poll no faster than every 15 minutes; an always-on
dashboard should run on BASIC or above. Going over returns `429` with a
`Retry-After` header — the body says whether the minute limit or the daily
quota tripped (`resets_at` gives the exact daily reset instant).

**Conventions**

- Timestamps are UTC ISO 8601 with a `Z` suffix.
- Lists return `{data, meta}`; single resources return the object directly.
- `limit` defaults to 50, caps at 200; paginate with `offset`.
- **Ignore unknown fields.** A client that rejects unrecognised fields will break. Every official SDK parses
  permissively for this reason. The full rules are under [Compatibility within v1](#compatibility-within-v1) below.

## Versioning

### Compatibility within v1

Stated 2026-12-27. The API is versioned in its path. Everything under `/api/public/v1` follows these rules.

**What we may add at any time**. We may add endpoints, optional parameters, fields, values in a vocabulary marked open, and channels or message types you must ask for. New error codes may appear inside an HTTP status class we already use.

**What we do not change inside v1**. We do not remove or rename a field, change its type or meaning, or make an optional parameter required. We do not send a new message type on a channel you already subscribe to unless you asked for it. We do not add a value to a vocabulary marked closed. A webhook gets a new event kind only after you add that kind to the hook's `events`.

**Open and closed vocabularies**. Four vocabularies are closed: the fixture `status`, `tier`, the sides `1` and `2`, and `format`. Every other vocabulary in this reference is open, the match `outcome` included. In `openapi.yaml` each enum carries `x-vocabulary: open` or `x-vocabulary: closed`.

**What your client should do**. Your client should ignore unknown fields and unknown message types, and treat an unknown open value as "other". Branch on the HTTP status first and on the `error` code second.

**Deprecation**. When we plan to retire something we mark it deprecated in the changelog, with the date it stops. The old behaviour stays for at least 90 days after that entry.

**Corrections**. A fix to a value we served wrongly is a correction, not a breaking change. A corrected result raises the match's `result_version`. A change to how a field is derived is listed in the changelog.

**Version numbers**. The path version changes only for a breaking change. The specification version `1.x.y` counts documentation releases. From 1.13.105 on, `x` rises when an endpoint, a message type or a webhook behaviour is added, and `y` when only the wording changes. Each operation names the version it arrived in as `x-since`. The root list `x-frames` does the same for every stream message type. One frame predates these rules: `score_withdrawn`, sent on the score channels since 2026-09-23.

### Release checks

CI lints every change with [Redocly CLI](https://redocly.com/docs/cli/) and runs a
structural contract check (server URL, both auth schemes, `operationId` on every
operation, a documented 401 on every authenticated operation) on every push.

The build also fails when `info.version` differs from the newest heading in [`CHANGELOG.md`](CHANGELOG.md). It fails on an enum with no `x-vocabulary` mark, and on an operation with no `x-since`. [`scripts/spec_drift.py`](scripts/spec_drift.py) compares this spec with another copy of the contract. It lists every path, parameter, property and vocabulary value that only one of the two holds.

## Contributing

Found a mismatch between this spec and what the API actually returns? That's a bug worth
reporting — [open an issue](https://github.com/livetennisapi/openapi/issues) with the
endpoint, the request, and the response you got.

## Related

Everything in the Live Tennis API developer surface:

| | Install | Source | Package |
|---|---|---|---|
| Python client | `pip install livetennisapi` | [repo](https://github.com/livetennisapi/livetennisapi-python) | [package](https://pypi.org/project/livetennisapi/) |
| JavaScript / TypeScript client | `npm install livetennisapi` | [repo](https://github.com/livetennisapi/livetennisapi-js) | [package](https://www.npmjs.com/package/livetennisapi) |
| MCP server for LLM agents | hosted at `https://mcp.livetennisapi.com/mcp`, or `npx livetennisapi-mcp` | [repo](https://github.com/livetennisapi/livetennisapi-mcp) | [package](https://www.npmjs.com/package/livetennisapi-mcp) |
| Vercel AI SDK tools | `npm install livetennisapi-ai` ([guide](https://docs.livetennisapi.com/ai-sdk.html)) | [repo](https://github.com/livetennisapi/livetennisapi-ai) | [package](https://www.npmjs.com/package/livetennisapi-ai) |
| CSV, JSON Lines and Parquet export | `pip install livetennisapi-export` ([guide](https://docs.livetennisapi.com/export-formats.html)) | [repo](https://github.com/livetennisapi/livetennisapi-export) | [package](https://pypi.org/project/livetennisapi-export/) |

The [client libraries page](https://docs.livetennisapi.com/client-libraries.html) lists every client library with its latest version and minimum runtime. It also shows which endpoints each language client covers.

The [SportsML page](https://docs.livetennisapi.com/sportsml.html) maps the score object to IPTC SportsML 3.1. Its synthetic test fixtures are in [examples/sportsml](examples/sportsml).

- **API reference** — <https://docs.livetennisapi.com> ([plain-HTML version](https://docs.livetennisapi.com/reference.html), no JavaScript required)
- **Website and plans** — <https://livetennisapi.com>
- **Get a free key** — <https://livetennisapi.com/subscribe/free>
- **Discord** — <https://discord.gg/f8WUZHgDm6>
- **GitHub organisation** — <https://github.com/livetennisapi>

## Licence

The specification document in this repository is MIT licensed — generate clients, vendor
it, do what you like with it.

Use of the **API service itself** is governed by the
[Terms of Service](https://livetennisapi.com/terms).

## Affiliate program

Know developers who need tennis data? The [affiliate program](https://affiliates.livetennisapi.com/program) pays 51% recurring commission for the life of every referred subscription — 30-day cookie, and the people you refer get 10% off.
