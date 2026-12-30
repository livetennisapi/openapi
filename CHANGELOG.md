# Changelog

All notable changes to the specification are recorded here.

The API surface is versioned as `v1`. What may change inside `v1`, and what never does,
is stated under "Compatibility within v1" in the description of `openapi.yaml`.

## [1.16.0] - 2026-12-31

### Added
- **Decline reasons on the WebSocket `subscribed` ack (ULTRA).** When the ack leaves out a signal you asked for, `declined` names it with a reason.
- **A misspelt signal name comes with the name we expect.** Ask for `point` and the ack answers `unknown_signal` with `did_you_mean: "points"`.
- **`GET /ws-token` names each channel family that is not delivering at present (ULTRA).** It lists them under `unavailable`, keyed by `point`, `signal` or `status`, each with a reason.
- **Two new open vocabularies.** `declined[].reason` is `unknown_signal`, `plan_required` or `unavailable`. `unavailable.<family>.reason` is `unavailable` or `plan_required`.
- **A client that reads only `type`, `topics` and `signals` sees what it saw before.** `declined` and `unavailable` appear only when something is left out. Keys below ULTRA are refused as before, with the same answer.

## [1.15.0] - 2026-12-31

### Added
- **Webhook event ids (ULTRA).** Every webhook delivery carries `event_id`, after `delivery_id`. It is the same on every delivery of one event, so dedupe on it.
- **Three new delivery headers.** `X-LTAPI-Event-Id` and `X-LTAPI-Delivery-Id` repeat the two ids. `X-LTAPI-Attempt` gives the attempt number, `1` at present.
- **Delivery state on `GET /webhooks` (ULTRA).** Each webhook carries `state`, `paused_until`, `delivering`, `not_delivering_reason` and `deliveries_24h`, so a silent webhook says why.
- **`GET /webhooks/{webhookId}/deliveries` (ULTRA, direct keys only).** It lists the failed deliveries of the last 72 hours, newest first, and the counts of each minute. A successful delivery is only counted.
- **Two new open vocabularies.** `state` is `active`, `paused` or `disabled`. `not_delivering_reason` is `disabled`, `plan`, `paused` or `event_kind_unavailable`, and null while delivering.

### Changed
- **Events of one match reach a webhook in order, one at a time.** Different matches and webhooks are sent side by side. One slow endpoint no longer delays the other webhooks.
- **Up to 1,000 events wait for one webhook.** When another arrives, the oldest waiting event is dropped and counted as `dropped` in the delivery log.

## [1.14.0] - 2026-12-31

### Added
- **Quote modes on the per-point price history (ULTRA).** `GET /history/matches/{matchId}/prices` takes a new optional `quote_mode`, with the values `legacy`, `detailed` and `strict`. Without the new parameters the read is unchanged for every plan.
- **`detailed` shows each side's own quote time.** Each side keeps the default quote and also carries `observed_at`, its own `lag_seconds` and `synthetic`. A side's `lag_seconds` below zero means its quote was observed after the point.
- **`strict` serves only quotes observed at or before the point.** Any other side is `null`, and the row's `withheld` names it with the reason `after_point`, `too_old` or `too_recent`. `meta.withheld_counts` counts them on the page.
- **`max_quote_age` and `min_lead_seconds` bound a strict side's age at the point.** Each takes whole seconds from 1 to 86400. `meta.point_clock` is `capture`, because `at` is our capture time of the completed point. A quote just before it can already reflect the point.
- **`synthetic` says whether a side's bid and ask were estimated.** It is `null` when we cannot tell. Rows written before we kept this flag read `null` until we fill them in from the stored ticks.
- **The new parameters are ULTRA only.** A PRO key kept from 30 December 2026 still reads the route. If it sends `quote_mode`, `max_quote_age` or `min_lead_seconds`, it gets `403 upgrade_required`.

## [1.13.110] - 2026-12-30

### Changed
- **The men's doubles table (`atp_doubles`) is full depth again from the week of 2026-12-28.** That week holds 2,844 rows, ranks 1 to 2844.
- **We load the full table of each new men's week once the publisher posts it.** It is stored under the Monday the publisher dates it.
- **The Mondays from 2026-09-07 to 2026-12-21 still have no men's table.** The publisher keeps no past table, so they stay missing.
- **A week can still be shallow.** If we could not load a Monday's full table, that week holds about the top 500, or nothing. `meta.total` on the listing shows the depth of the week you were served.
- **The 2026 ranking tables package now holds the full men's table of 2026-12-28.** Check `built_at` on the manifest.

## [1.13.109] - 2026-12-30

### Added
- **Men's doubles results of the 2000 to 2020 seasons (ULTRA).** `GET /history/archive/doubles` and `GET /history/archive/doubles/{archiveDoublesId}` serve 26,399 men's doubles results, with both teams and all four players. Each doubles result carries the round, the surface, the score as published and the outcome. `meta.coverage` lists the results held per season. Not held: women's doubles, and doubles results before 2000 or from 2021 and 2022. The 2020 season holds results up to early March only. A History plan does not open these two routes.
- **The `Error` schema lists the fields of an upgrade body.** A `403 upgrade_required` body carries `capability`, `docs`, `upgrade_channel` and `upgrade_tier`. A direct key's body also carries `upgrade_url` and `upgrade_price_usd_month`. A `429 rate_limited` body carries them too when we know the caller, without `capability`. The API already sent these fields, and no response changed.

### Changed
- **Bulk history packages are on ULTRA since 30 December 2026.** The `/history/packages` routes, every kind and format, are part of the ULTRA plan. Customers whose Pro subscription was active when the change took effect keep them while that subscription runs. A Pro subscription started later does not include them. History plans are unchanged.
- **Match events are on ULTRA since 30 December 2026.** `GET /matches/{matchId}/events`, `GET /events`, `GET /players/{playerId}/stoppages` and its alias `GET /players/{playerId}/injuries` are part of the ULTRA plan. Customers whose Pro subscription was active when the change took effect keep them while that subscription runs. A Pro subscription started later does not include them.
- **Market prices are on ULTRA since 30 December 2026.** `GET /markets`, `GET /markets/{matchId}/prices`, `GET /matches/{matchId}/prices` and the per-point price history `GET /history/matches/{matchId}/prices` are part of the ULTRA plan. So are the `market` and `market_price` fields of `GET /matches/{matchId}`. Customers whose Pro subscription was active when the change took effect keep them while that subscription runs. A Pro subscription started later does not include them.
- **The rankings listing is on ULTRA since 30 December 2026.** `GET /rankings?system=` without player ids is part of the ULTRA plan. Customers whose Pro subscription was active when the change took effect keep it while that subscription runs. A Pro subscription started later does not include it.
- **Player statistics are on ULTRA since 30 December 2026.** `GET /players/{playerId}/stats` is part of the ULTRA plan. Customers whose Pro subscription was active when the change took effect keep it while that subscription runs. As before, their reads carry no `serve_return` block. A Pro subscription started later does not include it.
- **Refusals and `GET /usage` follow these moves.** Without access, a moved feature answers `403 upgrade_required` with `upgrade_tier` `ultra`. On a Pro key, `GET /usage` carries `moved_to_ultra`, which says for each moved feature whether that key keeps it. Pro keeps its 10,000 calls a day and 300 a minute. A Pro subscription started after the change carries the Basic data.

### Fixed
- **A charted match keeps its `charting_match_id`.** Since 30 December 2026 a rebuild of the charting tables never changes the id of a charted match. A newly charted match gets an id never used before. Before, a rebuild numbered the matches again, so a stored id could point at another match.
- **The charting coverage note states the real count.** The `coverage` text of `GET /charting/players` and `GET /charting/matches/{chartingMatchId}` said 11,803 charted matches. The table holds 12,412. The text now states the count of charted matches we hold.

## [1.13.108] - 2026-12-29

### Added
- **A list of the charted matches with statistics (ULTRA).** `GET /charting/matches` lists every charted match that has charting statistics, newest first. Each row carries the `charting_match_id` that `GET /charting/matches/{chartingMatchId}` takes. It also carries the same match's `rally_match_id` and our `match_id`, each null when there is none. The list takes the filters, paging and order of `GET /rally/matches`. Pass `rally_match_id` or `source_id` to map one match in one call. `source_id` is the stable text key of the charted match. Rows of `GET /rally/matches`, `GET /rally/matches/{rallyMatchId}` and `GET /history/matches/{matchId}/rally` now carry `charting_match_id`, or null when the match has no statistics. `GET /charting/matches/{chartingMatchId}` now carries `rally_match_id`, `source_id` and `match_id`. Measured on 29 Dec 2026, 12,412 matches have charting statistics, and each has a rally row. 20 of 12,432 rally matches have no statistics. 3,453 rally matches link to one of our matches.

### Changed
- **Webhooks pause on failures.** Since 2026-12-28 a webhook pauses after 20 failed events in a row over at least 60 seconds. A paused webhook is not disabled. Pauses last 1, 5, 15, then 30 minutes. After a pause we send the next event, and one successful event ends the pauses. Failures disable a webhook only after 24 hours with no successful delivery, or after 50 answers in a row of `401`, `403`, `404` or `410`. Before, 25 failures in a row disabled a webhook. Events that arrive during a pause are not sent later. The next `score` delivery of a match carries its full current score. `GET /webhooks` shows a paused webhook with `enabled: true`, its `consecutive_failures` and its `last_error`. A disabled webhook shows `enabled: false`. Delete it and register it again to resume. The `POST /webhooks` description, the `Webhook` schema and the troubleshooting section of `push-feed-and-webhooks.html` state the rules.

### Fixed
- **The native WebSocket stream now sends `score_withdrawn`, as the docs state.** Before 2026-12-29 the native stream could miss these frames, and `GET /matches/{matchId}/withdrawals` holds every one.
- **`stale` on a tape row now describes the match.** On `GET /history/matches/{matchId}` of a live match, only the newest tape row can read `stale: true`. It reads `true` once its age reaches the Score object's threshold, 120 s at present. Every older row reads `false`. Before, every row older than 120 s read `true`, so a filter on `stale` dropped most rows of a live tape. `age_seconds` on a tape row is unchanged. It is still the age of that row. This applies to every plan that reads the tape.

## [1.13.107] - 2026-12-28

### Changed
- **Men's doubles rankings are about 500 deep from 2026-12-28.** `GET /rankings?system=atp_doubles` serves 500 rows for the week of 2026-12-28, ranks 1 to 499. The table we can load lists about the top 500. The 156 weekly men's tables from 2023-01-02 to 2026-08-31 are full depth, with 2,792 rows on 2026-08-31. They are still served by `as_of`. No men's table exists for the Mondays from 2026-09-07 to 2026-12-21, so a listing with `as_of` in that span serves the table of 2026-08-31. The per-player read answers the player's row from the newest table that lists him. So a player outside the new top 500 still gets his row of 2026-08-31, with that `effective_date`. To tell a current rank from an old one, compare a record's `effective_date` with the listing's `meta.coverage.effective_date`. From 2026-12-28 a men's `player_name` is spelled as the new table prints it. `wta_doubles` is complete, with weekly tables to 2026-12-28. The 2026 file of the `ranking_tables` package holds the same men's weeks. The `GET /rankings` description states all of this.

### Added
- **The spec lists fifteen fields the API already served.** No response changed. On `GET /history/matches/{matchId}` it adds `meta.model_rows`, and on each tape row `age_seconds`, `stale`, `deciding_set`, `deciding_match_tiebreak_next`, `win_probability_p1_model` and `win_probability_meta`. On a tape row `age_seconds` and `stale` describe the age of that row, not the freshness of the match. On `GET /matches/{matchId}` it adds `market_price`, the newest tick of its match-winner market, for PRO and above. On `GET /usage` it adds `subscription_state`, `paid_until`, `resumes_at` and `history_limits`. On the meetings of `GET /h2h` it adds `match_id`, `archive_match_id` and `round_code`. Each new enum carries its open or closed mark.

## [1.13.106] - 2026-12-27

### Added
- **The package `kind` vocabulary lists `ranking_tables`.** Both package routes already took this kind, and the spec did not list it. `GET /history/packages?kind=ranking_tables` lists the built years of the full weekly ranking tables, one file set per year. `GET /history/packages/{period}?kind=ranking_tables` returns one year, with `period` as `YYYY`. The files hold every position of every published week of `atp`, `wta`, `atp_doubles` and `wta_doubles`, whether or not we track the player. Each JSONL line has the field set of the `GET /rankings` listing for its week. The CSV columns are named in `HistoryPackage`. It needs ULTRA, a History Pro/Business subscription or an active one-off package window, the same as `rankings`. The value is new in the `kind` parameter of both routes and in `HistoryPackage.kind`. The `bad_period` row on the errors page names it among the yearly kinds.
- **`verdict.reason` and `Incident.kind` are enums marked open.** Both listed their values in the description only. The values are unchanged: eight reasons and four incident kinds. Each field now carries `x-vocabulary: open`, so a new value can still arrive within v1. In 1.13.103 we kept `reason` a plain string so that a client which checks enum values would accept a new one. Since 1.13.105 each enum carries an open or closed mark, so a listed value no longer reads as a closed list. If your generated client checks enum values, generate it as the README says under "Unknown values".
- **`BroadcastSlate` and `ScoreWithdrawals` are named schemas.** They are the bodies of `GET /broadcast/live` and `GET /matches/{matchId}/withdrawals`. Their fields are the ones the spec wrote inline before. A client generated from this spec gets a type with each name, and the reference links each body to its table. No response changed.

### Fixed
- **The `compression` key of a package file says which files are gzipped.** It said every yearly kind ships gzipped. Only the `rally` and `archive` yearly files and the points_complete addendum do. The `elo`, `archive_tape` and `ranking_tables` files are not compressed. Read `compression` on each file entry. Behaviour did not change.

## [1.13.105] - 2026-12-27

### Added
- **Compatibility within v1.** A new section of the spec description states what we may add and what never changes inside v1. It also names the closed vocabularies and says what your client should do. A removal is announced in the changelog at least 90 days ahead. The README states the same rules.
- **Every enum says whether it is open or closed.** Each enumerated field and parameter carries `x-vocabulary: open` or `x-vocabulary: closed`, and the reference prints the word beside its values. Four vocabularies are closed: the fixture `status`, `tier`, the sides `1` and `2`, and `format`. Every other vocabulary is open, the match `outcome` included. The vocabulary page and its JSON file carry the same mark.
- **Each operation and stream message type names the spec version it arrived in.** Every operation carries `x-since`. The new root list `x-frames` names every message type of the native WebSocket and the push feed. Each carries its own version and the `signals` value that turns it on. The reference and the push feed page show both as tables.
- **Generated clients and unknown values.** Some generated clients refuse a value their enum does not list. The README and `results/codegen-compat.md` name the generators that did so on 27 Dec 2026. They also give the one command that makes such a client accept the value.

### Fixed
- **Odds documentation: one retention rule per kind of tick.** A sentence said all ticks are deleted after 30 days. That was wrong for in-play ticks, and the sentence is gone. `GET /matches/{matchId}/prices` states the four rules, and the other two price routes point to them. Behaviour did not change.
- **Live points are on for every ULTRA key**, on both streaming feeds and on webhooks. The reference said they were off by default. The `/ws-token` description now says when each channel family appears, and that `divergence` is not available at present. Behaviour did not change.
- **Per-point price history: `lag_seconds` carries no sign.** The reference promised a negative lag for a quote observed after the point. No field carries that sign. The text now gives the measured share of such quotes and says not to treat a row's price as known before the point.
- **The match `outcome` is an open vocabulary.** Its description called it closed in the first sentence and open in the last.
- **Analysis: the `has_analysis` filter says which analysis needs a mapped market.** The pregame profiles and the market-free model number need none.
- **Live points: how late the serve and outcome tags land is stated per tag and tour**, measured on 27 Dec 2026. UTR rows carry no outcome tag. A few ITF singles matches carry a serve number, and the reference now says so.
- **Live points: a later `point_update` replaces a row's tags, nulls included.** The reference said a stated tag only ever fills a null.
- **Live points: ITF doubles draws now state ace and double fault on most matches.** The reference called them a growing minority.
- **Live points: the cadence figures were measured again**, for 20 to 26 Dec 2026.

### Changed
- **The client libraries page names the current releases.** Nine rows were behind their registries. Python now reads 1.8.1, JavaScript 1.10.4 and Go 1.3.1. PHP reads 1.2.1, .NET 1.2.2 and Swift 1.2.2. The MCP server reads 1.7.2, the AI SDK tools 1.3.3 and the LangChain integration 0.2.1. The code samples name the same client versions. None of these releases changed a method name.

## [1.13.104] - 2026-12-26

### Changed
- **Monthly packages rebuilt with a correction file, label `rebuild-2026-12-24`.** Each monthly point-by-point package from 2023-01 to 2026-12 whose lines changed was rebuilt once. Each rebuilt month lists a correction file under that label, with one row per changed field of a match line. It covers corrected winners and final scores, doubles winners, doubles teams that named the wrong person, ITF start times and tournament links. `GET /history/packages/{period}?format=corrections&label=rebuild-2026-12-24` streams the file of one month. `corrected_at` is the same on every row of a month. If you hold a month, apply its file or download the month again, and check the new `sha256`. The `format` parameter of that endpoint describes the file, and the `label` of a package file entry names it.

### Added
- **The Event object lists `match_won`.** The events feed carries a `match_won` row for a match we watched end, and its `player` is the winner. Since 2026-12-24 the row is written once per match, when we read a score that ends the match under its own format. Every set must be a finished set. Where a ten-point tiebreak decides the match, it must be finished. The row carries `basis` `observed`. A score that only looks like the end writes no row. The row is then written when we read the real final. A retirement, a walkover and a default write no `match_won` row. For those, read the match's `outcome` and `winner`. Rows written before that date carry no `basis`. Some of them were written while the deciding tiebreak or the last set was still in play. The tennis data vocabulary lists the new code.
- **A corrected result gets a new `match_won` row, with `basis` `restatement`.** A result correction can change the `winner` of a completed match. Since 2026-12-24 the old `match_won` row is then no longer served, and one new row is written. The new row names the published winner. Its `at` is the instant the match ended, and null where we hold no close time. Its `detected_at` is the instant of the correction. Its `timestamp`, and its `id` on `GET /events`, are those of the correction. Read `basis` before you treat a `match_won` row as a match that has just ended. Nothing is pushed for the new row. The `status` frame and `result_version` announce the correction. On a finished match a `match_won` row is served only where it names the match's `winner`. A match that had no such row gets none.
- **A head-to-head meeting can carry `winner_basis`.** Since 2026-12-24 a current meeting on `GET /h2h` counts for the winner its match object publishes. The rule is that of `GET /matches/{matchId}`, and the meeting carries that match's `outcome`. A retirement, a walkover or a default counts for the player who did not withdraw, whatever the sets say. A winner marked `winner_basis: "settlement"` counts, and the meeting carries that key so you can leave it out. The key is present only when it applies, as on the Match object. A match whose record stops short with no stated winner is `undecided`. Before that date the sets leader of the last recorded state decided each meeting.

### Fixed
- **The correction file names its sixth column `catalogue`.** The `format` parameter of `GET /history/packages/{period}` listed that column as `source`. The column was called `source` before 2026-09-24, and its value is unchanged. A file written before that date keeps the old header until its package is next rebuilt, so read either name.
- **The `format` parameter describes how a rebuilt package makes its correction file.** The file labelled `rebuild-2026-12-24` is made like the one labelled `rebuild-2026-11-25`. The spec named that label and did not describe its file. It now states which parts of a match line a rebuild compares, and what each `catalogue` value of such a file means.

## [1.13.103] - 2026-12-24

### Added
- **`verdict.reason` lists its values, and `foreign_final` is one of them.** The `reason` of a refused score state was a bare string in the spec. Its description now lists the eight values and what each means. Seven come from the checks that run when a state is read or published: `illegal_completed_set`, `corrupt_games`, `ragged_games`, `unverified`, `side_mirror`, `uncorroborated_jump` and `uncorroborated_set_jump`. The eighth, `foreign_final`, was served and not documented. It means the state was the final score of another match, published on this match by mistake and removed later. A correction writes it after the fact. The live checks never do, and no stream frame announced it. You read it from the withdrawal record: `GET /matches/{matchId}/withdrawals`, `GET /matches?withdrawn_since=` and the `verdict` of `GET /matches/{matchId}/score?sequence=N`. Its `kind` is always `withdrawn`. The record holds 17 states with this reason, all withdrawn on 2026-09-29. Records are kept 90 days, so these 17 are served until at least 2026-12-28. The type stays an open string, so a client that validates against the spec is not affected. No response changed.

## [1.13.102] - 2026-12-24

### Added
- **The spec now lists what the API already served.** On 2026-12-24 we compared the spec with the code behind the API, field by field. Every item in this release was already live. No response changed that day.
- **The Match object lists `gender`, `court`, `created_at` and `updated_at`.** All four are served on every match surface: the match lists, the match detail and `GET /history/matches`. `gender` is `men`, `women` or null, in the vocabulary of the `gender=` filter (served since 2026-09-09). `court` is the court an ITF World Tennis Tour match is scheduled on, such as `Court 3`, and null for every other match (since 2026-10-12). `created_at` is when we first recorded the match (since 2026-09-23). `updated_at` is the change clock that `updated_since=` reads (since 2026-08-12). The spec named `gender` only on the Fixture object.
- **The Tournament object lists `gender` and `updated_at`, and `GET /tournaments` lists `category=` and `gender=`.** `category=` takes one value of the `category` field, and an unknown value is a `400 bad_category`. `gender=` takes `men` or `women`.
- **`GET /fixtures` lists `from=`, `to=` and `status=`.** `from=` and `to=` open a window that reaches up to about 30 days into the past. Use it to find a fixture that was cancelled or postponed. An earlier `from=` is a `400 window_too_old`. `status=` takes one value of the fixture status set. All three are served since 2026-08-18.
- **`GET /history/matches` lists `updated_since=` and `cursor=`.** This is the change feed that `GET /matches?status=completed` has. It returns rows by the time they changed, oldest first, with `meta.next_cursor` and `meta.watermark`. It cannot be combined with `from=` or `to=`.
- **`GET /matches/{matchId}/points` lists `basis=`, `basis_forced`, `point_cadence` and `score_watermark`.** `basis=live` returns the stored point stream of a completed match where the default would return the reconstruction, and the page then carries `basis_forced: true` (since 2026-09-23). `point_cadence` says how the points reached us, `realtime` or `batched` (since 2026-09-24). `score_watermark` says whether the newest stored point reaches the score you can read now (since 2026-09-23).
- **Correction files can be read one repair at a time.** A `corrections` entry in a package manifest carries `label` and `rows`. `GET /history/packages/{period}?format=corrections&label=` returns that one file. An incident with a correction file names the same `label` (since 2026-09-24).
- **`GET /ws-token` lists `model_fields=` and four more channel names.** `model_fields=off` returns the score-only channels, one frame per state with no model keys. The response echoes the choice in `model_fields` (since 2026-10-23). The `channels` object also lists `signal_match`, `signal_slate`, `status_match` and `status_slate` while those feeds are on. The description named these channels. The schema did not.
- **`system=elo_live` is in the rankings vocabulary.** It is the nightly continuation of the as-of Elo tape for the weeks after its head (since 2026-09-24). It is for ULTRA keys and answers per player only. An Elo record carries `last_included_result`. `meta.coverage.live_ladder` describes the ladder, and `meta.coverage.newest_available` is keyed by system when `elo_live` is asked for.
- **The Score object lists six more fields.** `origin` says whether a state was observed live or rebuilt afterwards (since 2026-09-23). `received_at` is when the state reached us (since 2026-09-24). `deciding_set` and `deciding_match_tiebreak_next` say which deciding-set format the model priced (since 2026-09-24). `tiebreaks` and `tiebreaks_source` give the closing score of each 7-6 set on the detail of a completed match (since 2026-09-23).
- **The statistics response lists what its counts rest on.** `points_basis`, `games_from_tape`, `in_progress_games`, `tiebreak_sets_excluded` and `tiebreak_entries_excluded` sit beside the two families. Each family carries `complete`, which says whether it covers the whole match (since 2026-10-12).
- **The Error object lists `scope` and `free_history_taste`.** `scope` is on a `429 rate_limited` body and reads `plan`, `day` or `platform`. `free_history_taste: "used"` is on the `403 upgrade_required` body of a history endpoint, once a free key has spent its 20 history calls of the month.
- **The Analysis object lists `profiles` and `profile.components`.** `profiles` holds every profile of the match, oldest first. `components` holds the inputs behind a rating-based pre-match forecast (both since 2026-09-24).
- **The Market object lists `opening`.** It is the first price tick we stored for the market, or null when we hold none (since 2026-09-23).
- **The history tape lists `stats` and four more `meta` fields.** `stats` holds the final per-player statistics of a completed match, or null (since 2026-09-24). `meta.corrections` lists corrected set scores on a clean read. `meta.mirrored_rows`, `meta.observed_index` and `meta.score_watermark` are served since 2026-09-24.
- **An event lists `player_id`.** It is the roster id behind `player`, or null where `player` is null (since 2026-09-23). It is on `GET /matches/{matchId}/events`, `GET /events` and the stoppage frames.
- **`GET /history/coverage` lists `inventory`.** It counts completed matches by year, tour, draw, surface and tier. Each group states how many matches hold a tape and the share that is point-complete (since 2026-09-23).
- **The head-to-head `stats` block has a schema.** `HeadToHeadStats`, `HeadToHeadStatsSide` and `HeadToHeadCurrentStats` name its fields. The spec typed it as a bare object.
- **The broadcast endpoints list their errors and required keys.** `GET /broadcast/live?tour=` takes `atp`, `wta`, `challenger`, `itf` or `juniors`, and another value is a `400`. `GET /broadcast/match/{matchId}` answers `410` for a merged match, as `GET /matches/{matchId}` does. Every key of the broadcast object is marked required, because each is present on every read.

### Fixed
- **`winner` is 1 or 2 and is never null on a match.** The spec typed it as an integer or null. The API omits the key when nothing decides the winner. It never sends null there. The `outcome` description said `winner` is null on an `unresolved` match, and now says the key is absent. The `status` frame and the broadcast object are different: they do send `winner: null`.
- **Measured counts and `tiebreak_final` are never null.** The 48 count fields of the measured match statistics were typed as integer or null. A count we do not hold is omitted, so the type is now integer. The seven `_pct` fields can still be null. `tiebreak_final` on a history tape row is an array on the row that closes a tiebreak set and absent on every other row.
- **The results archive runs from 1967 to 2022.** The spec and the guides said 1968 to 2022. The archive holds 1,485,752 results of tournaments that began from 1967-12-25 to 2022-12-26, measured 2026-12-24. Of these, 35 are from events that began in the last week of 1967. The 977,903 results with no point-by-point tape are those of 1967 to 2012. No data changed.

## [1.13.101] - 2026-12-24

### Added
- **A winner that rests on a market settlement carries `winner_basis`.** Since 2026-12-24 a match we did not see end can carry a `winner`. Before that date such a match closed with `outcome: unresolved` and no `winner`. It stayed that way until a scoring authority confirmed the final. Now there is one more case. When no scoring authority holds the final and the match-winner market of the match settled on one player, the match takes that `winner`. The match then also has the new key `winner_basis: "settlement"`. The settlement names who won. It says nothing about the score or about how the match ended. So `score` stays the last state we observed, and `status`, `event_status` and `outcome` do not change. On most such matches `outcome` still reads `unresolved`. The change is a correction. `result_version` goes up, and `GET /matches/{matchId}/status-history` gets a `restatement` row. A void settlement names no one. When an authority later proves the final, the `winner` is taken from that final and `winner_basis` goes away. `result_version` goes up again. On the Match object the key is absent unless it applies. On the `status` frame of the native `/ws` and of the push feed it reads `"settlement"` or `null`. If you settle on `winner`, read `winner_basis` with it. The `outcome` and `winner` descriptions of the Match object say this too.

## [1.13.100] - 2026-12-23

### Changed
- **Name searches ignore accents.** Since 2026-12-23 `GET /players?search=` and `GET /tournaments?search=` ignore case and accents. That holds for the name you type and for the stored name. `search=Świątek` finds `Iga Swiatek`, and `search=Cina` finds `Federico Cinà`. `search=Sao Carlos` finds `W15 São Carlos`. Before that date an accent on either side returned nothing. Letters with no base letter follow fixed pairs, such as `ß` and `ss`. Nothing else is transliterated, so `Müller` matches `Muller`, not `Mueller`. Three more filters also try the typed name with its accents removed. They are `name=` on `GET /history/archive/matches` and `GET /history/archive/players`, and `player=` on `GET /rally/matches`. There `name=Björn Borg` finds `Bjorn Borg`. In all five parameters `%` and `_` are literal characters now. In the two `search=` parameters they acted as wildcards before that date. `GET /h2h`, `GET /history/archive/career` and `GET /charting/players` are unchanged. They ignore case and do not ignore accents. The five parameter descriptions now state this. No field or endpoint changed.
- **UTR Pro Tennis Tour matches carry a draw and a gender.** Since 2026-12-23 a UTR Pro Tennis Tour match reads `draw: singles` and a `gender` of `men` or `women`. Before that date both read null, so the `draw=` and `gender=` filters matched no UTR match. Both filters now include them on the match listings. `?tier=utr&draw=singles` returns the UTR singles matches, and `?tier=utr&gender=women` is the women's UTR slice. Every UTR event is a singles event. The `tour` of a UTR match stays null, because UTR is not one of the five tours. Select these matches with `?tier=utr`. The `draw` and `gender` filter descriptions say so, and so do the `tour` and `draw` fields of the Match object. No field or endpoint was added or removed.

## [1.13.99] - 2026-12-17

### Fixed
- **The status frame is in the spec.** The native `/ws` sends a `status` frame for `signals:["status"]`, and the push feed has carried it on `status:match:{match_id}` / `status:slate` since 2026-08-26. The spec named neither. It fires when a match retires, walks over, is postponed or cancelled, or a suspension clears, live or not. It carries `event_status`, `outcome`, `winner` and `withdrew`, the side that withdrew, so a retirement reaches a client as it is recorded. The `/ws-token` description now names the two channels, which its `channels` object lists as `status_match` / `status_slate` when they are on for the key. No field, frame or endpoint changed.

## [1.13.98] - 2026-12-16

### Fixed
- **The match list says it carries the score.** The summary of `GET /matches` said only that it lists matches by lifecycle status. Each row has always carried the match's latest `score`, with sets, games and points. So one `GET /matches?status=live` call reads the score of every live match, up to 200 per page with `limit=200`. Page on `meta.has_more` when more are live. A reader of the summary alone could take it for a list of ids and call `GET /matches/{matchId}/score` once per match. The summary now names the score. No field or endpoint changed.

## [1.13.97] - 2026-12-14

### Fixed
- **ITF World Tennis Tour matches carry their event's name and tournament link.** The ITF's own live scoring first lists many events under a sponsor's title. Later in the week it lists them by tier and city. Matches we created from it kept the event name they were created with. Their `tournament_id` came from a name lookup that could not tell one week of an event from the next. So qualifying matches of W15 Hua Hin and W35 Singapore could not be found by name or by `tournament_id`. Since 2026-12-14 the ingest renames such matches once the ITF lists the event by tier and city. It also links them to that week's tournament when we hold one. On 2026-12-14 we corrected 7,058 completed matches played from 2026-09-06 to 2026-12-14. Of these, 1,485 were renamed. 1,374 of them had carried the event's own title. Match 193652, for example, read "Magic Hotel Tours by FTT (Tunisia)" and now reads "M15 Monastir (Tunisia)". Match 213724 read "ANTALYA SERIES (Turkiye)" and now reads "W15 Antalya (Turkiye)". The other 111 had carried an earlier level name, such as "M15 HERAKLION (Greece)", now "M15 Heraklion (Greece)". 7,047 got the right `tournament_id`. Of those, 2,675 had none and 4,372 named another tournament, mostly the same event's previous week. Results, scores and winners did not change, so `result_version` did not move. Each changed match has a new `updated_at`, so `GET /matches?status=completed&updated_since=` returns it. Match 229588 had a sponsor's title and no `tournament_id`. It now reads "W15 Hua Hin (Thailand)" with `tournament_id` 10274. `GET /matches?status=completed&tournament_id=10274&from=2026-12-05&to=2026-12-08` returns 29 matches, this one included. Their names read "W15 Hua Hin (Thailand)" or "W15 Hua Hin", so filter by `tournament_id` to list an event's matches. No field or endpoint changed.

## [1.13.96] - 2026-12-08

### Fixed
- **A point value can be null.** `points` on the Score object and on a history tape row is `[p1, p2]`. The schema said each side is a string. A side is null when no point reading exists for that state, and a state with no reading at all is `[null, null]`. A strictly-validating client rejected those rows. Both schemas now allow null per side.
- **Measured percentages are numbers.** The seven `_pct` fields of the measured match statistics were typed as integers. Values such as `61.5` are served, and a strictly-validating client rejected them. They are now `number` or null.
- **`indoor` can be null on a match and on a tournament.** Null means we hold no venue record. Both schemas said boolean only.
- **An incident window can have a null `start`.** The schema said string only.
- **Four broadcast fields can be null.** They are `status`, `is_doubles`, `is_tiebreak` and `match_tiebreak` on the broadcast object.
- **A package manifest lists `corrections` files.** The `format` enum of `files` lacked the value the manifest already serves.
- **Match 229732 carries the right player.** This qualifying match of 2026-12-06 listed another player's record on side 1 from 2026-12-06 to 2026-12-08. The score and the winner were right throughout. The match now links the player who played it, and the 2026-12 history package was rebuilt on 2026-12-08 with the corrected link.

## [1.13.95] - 2026-11-30

### Added
- **`round_label` names a qualifying round in words.** A qualifying draw uses the main draw's round labels. They count back from the round whose winners qualify. So `round: "US Open - Final"` with `is_qualifying: true` is the last qualifying round, not the final. There the new field reads "Qualifying: round 3 of 3 (final round)". Only Grand Slam singles qualifying is numbered. Other qualifying rows read "Qualifying: <round>" or a bare "Qualifying". The field is null on every row whose `is_qualifying` is not true. It is on the Match object, on `Fixture` (always unnumbered), on `PlayerRecentMatch` and on the current `meetings` of `GET /h2h`. It is also the last field of the broadcast object, so every earlier field keeps its position. `round` and `round_code` are unchanged.
- **`is_qualifying` on recent matches and head-to-head meetings.** `recent` on `GET /players/{playerId}/stats` and the current `meetings` of `GET /h2h` now carry it. It has the same three values as on the Match object.

### Fixed
- **`event_status` lists `Defaulted` and `Awarded`.** Both values are served, 4 rows each on 2026-11-30, and a strictly-validating client rejected those rows. The description now gives the count of every value served on that date. The vocabulary page describes both codes.
- **What a null `is_qualifying` means.** The description said null marked rows written before the flag existed. That was wrong for 2023-2025, where the flag is stated on every row except 262 ATP matches. It now gives the measured state of each period as of 2026-11-30.
- **An `SF` qualifying row is not a qualifying semi-final.** It is the round before the last qualifying round. The `round` and `round_code` descriptions and the vocabulary page now say so. The description gives the count of each code over the 39,348 qualifying matches held on 2026-11-30.
- **`tiebreak_games_excluded` counts entries, not tiebreaks.** The field description and the `GET /matches/{matchId}/statistics` description said the live record collapses a whole tiebreak onto one entry. The field counts one entry per tiebreak point the record holds, plus the set's closing 7-6 entry. Both descriptions now say so.
- **The results archive spans 1967 to 2022.** The `GET /history/archive/matches` summary and the `archive` kind of `GET /history/packages` now say so. That kind holds 56 yearly files with 1,485,752 results, measured 2026-11-30.
- **The ITF serve split note is dated.** Over the 30 days to 2026-11-30, 0 of 4,328 ITF singles payloads carried a first-serve-in figure. None carried first-serve or second-serve points won.

## [1.13.94] - 2026-11-29

### Changed
- **A Grand Slam deciding-set tiebreak reads its final at 10.** In a Grand Slam's deciding set the breaker is played to 10, from 2022 at all four events and from 2019 at the Australian Open. Since 2026-11-29 the API reads those finals at 10, so 9-7 is set point and reads 10-7. The `tiebreaks` description on `GET /history/matches/{matchId}` now says so. The `tiebreak_final` description on the live point row says each set is judged by the same rule, and a recorded final short of 10 is not used there. While a match is live its deciding set is read from the match format. Once the match is complete, the history read is the reference. No field was added or removed.

## [1.13.93] - 2026-11-26

### Added
- **A tennis data vocabulary page and JSON.** `tennis-data-vocabulary.html` says what each closed code the API returns means. It covers tournament tiers and categories, tours, rounds, surfaces, draws, formats, statuses, results, match events, rankings, points and charted shots. That is 26 vocabularies and 181 codes, each with its own link. `tennis-data-vocabulary.json` carries the same table for code that validates or labels values. Both are built from `openapi.yaml`. The build fails when a code in the spec has no meaning, or when a meaning names a code the spec no longer has. The docs home, the topic menu, `sitemap.xml` and `llms.txt` link the page. Nothing on the wire changed.

## [1.13.92] - 2026-11-26

### Clarified
- **A push connection that goes silent.** The `GET /ws-token` description now says a connection can end with no close frame, when a network hop drops it. The server's heartbeat comes about every 25 seconds, so a client should treat 60 silent seconds as a close. It then reconnects at once with a fresh token, re-subscribes and catches up over REST. Nothing on the wire changed.

## [1.13.91] - 2026-11-21

### Clarified
- **What counts as a webhook delivery.** The `POST /webhooks` description now says that any 2xx response counts as a successful delivery. Redirects are not followed, so a 3xx response counts as a failed delivery toward the consecutive-failure count. The HMAC key is the secret string's UTF-8 bytes, for both signature headers. The troubleshooting section on `push-feed-and-webhooks.html` reads all three from the spec at build time. The build fails when the spec stops saying one of them. Nothing on the wire changed.

## [1.13.90] - 2026-11-21

### Added
- **Troubleshooting for webhook deliveries.** `push-feed-and-webhooks.html#troubleshooting` gives nine symptoms, each with its cause and its fix. They cover a URL that redirects, events left at the default and a body parsed before the HMAC. They also cover a hex value of the wrong length, a `t` outside the 5-minute window and a fallback to `X-LTAPI-Signature`. The last three are duplicate deliveries, a handler slower than the ~3s timeout and a webhook disabled after 25 consecutive failures. A verifier in Node and Python covers the signature checks. Both were run against deliveries signed as the spec describes. The limits and the date are read from the spec when the page is built. The build fails when the spec stops saying one of the phrases the section relies on. The page gains a contents list, the docs home card names the section and llms.txt links each entry. Nothing on the wire changed.

## [1.13.89] - 2026-11-20

### Added
- **The changelog as an Atom feed and a JSON Feed.** `changelog.atom` (Atom 1.0) and `changelog.json` (JSON Feed 1.1) carry every entry of this changelog. Each one has the version, the date, the items of each section, a summary and the client library versions the entry names. Both are written from the same parse as `changelog.html`. The build fails when either feed breaks its format or differs from the page. An entry's id is its anchor on the page, so a rebuild never shows an old entry as new. The changelog page and the docs home link both feeds in their head, and llms.txt lists them. Nothing on the wire changed.

### Fixed
- **The changelog page shows all 115 entries.** Fifteen headings from 1.1.0 to 1.9.3 were written with an em dash. The page folded them into the 1.9.4 entry as plain text. Each is now its own entry, and the build stops on a heading it cannot read.
- **Bold and code that wrap onto a second line render in full.** Six older entries showed raw asterisks and backticks there. Two links written in angle brackets showed the brackets. Both now render as on the rest of the page.

## [1.13.88] - 2026-11-19

### Changed
- **The client libraries page and the code samples name JavaScript 1.10.3.** It fixes requests in a browser, which all failed with "Illegal invocation" in 1.10.2. Its timeout now covers the response body as well as the headers. No JavaScript method changed, so every JavaScript sample keeps its call. The samples now link the source at the `v1.10.3` tag. The page also links the live scores web starter, a static page built on this client. Nothing on the wire changed.

## [1.13.87] - 2026-11-17

### Changed
- **The client libraries page and the code samples name R 0.2.1.** It now installs jsonlite, so a clean install can read responses. No R function changed, so every R sample keeps its call. The R samples now link the source at the `v0.2.1` tag. Nothing on the wire changed.

## [1.13.86] - 2026-11-17

### Changed
- **The client libraries page and the code samples name Swift 1.2.1.** It adds `Match.hasAnalysis`, `Match.hasMarket` and `Match.eventStatusUpdatedAt`. It also builds on Linux with Swift 5.10 again. No Swift method changed, so every Swift sample keeps its call. The Swift samples now link the source at the `v1.2.1` tag. Nothing on the wire changed.

## [1.13.85] - 2026-11-17

### Added
- **Code samples for the official clients.** Every operation now carries an `x-codeSamples` list. It starts with a curl call, then has one sample for each official client with a method for that operation. The samples cover Python 1.8.0, JavaScript 1.10.2, Go 1.3.0 and PHP 1.2.0. They also cover .NET 1.2.1, Dart 1.2.1, Swift 1.1.1 and R 0.2.0. The interactive reference lists them in the language picker of each operation. Of its own generated snippets it keeps only curl, which follows the values typed into Test Request. `code-samples/sdk-methods.yaml` records the method and the call of each client for each operation, read from the source of that version. `scripts/build_code_samples.py` writes the samples into the spec. The build fails when an operation has no entry in that file. It also fails when an entry names an operation the spec does not define, or when the samples are stale. Eleven operations have no client method yet, so they show curl only. Nothing on the wire changed.

## [1.13.84] - 2026-11-15

### Added
- **A SportsML mapping page and test fixtures.** `sportsml.html` maps every field of the `Score` object to the IPTC SportsML 3.1 element or attribute it becomes. Where nothing fits, it says so. Each SportsML name links to IPTC's schema documentation. A worked example shows a match decided by a match tie-break as score states and as a SportsML document. `examples/sportsml/` holds six synthetic matches under CC BY 4.0: a deciding-set tie-break, a match tie-break, no-ad games, a retirement, a walkover and a default. `check_fixtures.py` validates each document against the vendored IPTC schema and replays every point against the JSON states. The build fails when the `Score` schema gains a field the page does not map. The docs menu, the docs home, the sitemap, llms.txt and the README link the page. Nothing on the wire changed.

## [1.13.83] - 2026-11-12

### Added
- **A client libraries page.** `client-libraries.html` lists the eight official language clients and seven packages built on them. Each row has the install command, the latest published version, the minimum runtime, the licence and the source repository. A second table says whether each package covers REST, the live stream, file export and MCP. A third shows which endpoint groups each language client reaches, read from the source of each published version. The page ends with the smallest working call in each language, copied from that library's README. `scripts/check_client_versions.py` reads the registries again and names any row that is behind. The build fails when the page names an operation the spec does not define. The docs menu, the docs home, the sitemap, llms.txt and the README link the page. Nothing on the wire changed.

## [1.13.82] - 2026-11-12

### Fixed
- **The `Fixture` schema lists every field a fixture row carries.** `reason`, `match_id`, `gender`, `is_qualifying`, `created_at`, `updated_at` and `pregame_forecasts` have been on `/fixtures` rows since the dates in their descriptions. The schema named 13 of the 20 fields, so a generated client dropped the other seven. `Match` gains `pregame_forecasts` for the same reason. Schema only, the responses are unchanged.

## [1.13.81] - 2026-11-11

### Added
- **An export formats page.** `export-formats.html` explains how to export matches, fixtures, players, rankings and tournaments to CSV, JSON Lines or Parquet with `livetennisapi-export` 0.1.0. It says when each format fits and lists the six datasets with the endpoint and the plan each needs. It also covers paging, how nested fields become dotted columns and when the file is written. The read-back examples for pandas, DuckDB and R were run against files the package wrote. The build fails when the page names an endpoint, a column or a page size the spec does not have. The docs menu, the docs home, the sitemap and llms.txt link the page. Nothing on the wire changed.

## [1.13.80] - 2026-11-09

### Added
- **An errors and rate limits page.** `errors-and-rate-limits.html` lists every non-2xx status the spec documents and every `error` code. Each row says what causes it, what to do and which operations name it. It also covers the three 429 bodies and the WebSocket close codes. Statuses, codes and per-plan limits are read from the spec at build time, and the build fails when the written half disagrees with it. The retry section matches the official clients, Python 1.8.0 and JS 1.10.2. They retry a per-minute 429, any 5xx and dropped connections, and wait `Retry-After` when it is sent. They never retry a daily 429 or `abuse_throttled`. The docs menu, the docs home, the sitemap and llms.txt link the page. Nothing on the wire changed.

## [1.13.79] - 2026-11-09

### Fixed
- **The super-tiebreak example in `Score.games` reads right.** `[[6,4,10],[4,6,5]]` is `6-4 4-6 [10-5]`. The description said `6-4 3-6 [10-5]`, which does not match the array. Text only, the field is unchanged.
- **The `gender` parameter description lost a stray line.** A run of error codes from another parameter had been pasted at its end. Text only, the parameter is unchanged.

## [1.13.78] - 2026-10-29

### Changed
- **Shot-level winners and errors: where they are and when they are withheld.** The family is present where the statistics source counts it: the 2026 Grand Slam main draws (Wimbledon and the US Open near complete, the Australian Open and Roland Garros filling as the completed-match statistics fetch walks back) and the odd regular-tour match. The earlier note that it had not been available since 2026-07-12 described live payloads of the regular tour and is replaced. A family the source filled with zeros is now withheld: a side that won 20 points or more with every by-shot winner and error at 0 is not measured, and the whole family is omitted, totals included. 33 of 33 Roland Garros 2026 qualifying payloads carried such zeros.

## [1.13.77] - 2026-10-29

### Fixed
- **`/fixtures` and `/matches` tell one story.** A fixture bound to a match (`match_id` set) is served with the match's `status`, in the fixture vocabulary, and the match's `start_time`, read at request time. The match row moves within minutes of a schedule change; the fixture row followed the 6-hourly refresher, so the two endpoints could disagree on the same match for hours. A customer found a Vienna match `live` at 09:00Z on one and `upcoming` at 12:30Z on the other. A vendor-stated `cancelled` or `postponed` on the fixture is kept. A null `is_qualifying` on the fixture takes the match's value when the match states one.
- **A bare digit in the schedule's status field is no longer a match in play.** The day-ahead listing carries `1` on matches that have not started. It was read as a set in play, so 298 fixtures for 29 October were published as `live`. The digit is `live` only when the schedule's own in-play flag says so. The stored rows were restated the same day.

## [1.13.76] - 2026-10-28

### Added
- **`X-LTAPI-Signature-V1` on every webhook delivery.** The value is `t=<unix seconds>,v1=<hex>`, and the hex is HMAC-SHA256 of `<t>.<raw request body>` with your webhook secret. The timestamp is inside the signed string, so a captured delivery re-sent later under a new time no longer verifies. Each body also carries a top-level `delivery_id`, unique per delivery, to dedupe on. The `POST /webhooks` description lists the receiver checks: a 5-minute timestamp window, a constant-time compare and a dedupe on `delivery_id`. It also lists `score_withdrawn` among the `X-LTAPI-Event` values, which it had left out.

### Fixed
- **The webhook `events` enum matches what registration accepts.** `POST /webhooks` listed `stoppages`, which registration refuses with a 400, and the `Webhook` schema listed only `score` and `break_point`. Both now read `score`, `break_point`, `point`, `status`.

### Deprecated
- **`X-LTAPI-Signature`, the body-only webhook signature.** It does not cover the timestamp. We keep sending it unchanged until 2027-02-01, and deliveries sent from 00:00 UTC on that date do not carry it. Both headers use the same secret, so moving to the new header needs no re-registration.

## [1.13.75] - 2026-10-28

### Changed
- **Fields are described by what they hold.** Rounds, stoppages, per-point tags, statistics and surfaces now say what each value means and when it is null. Earlier entries in this changelog were reworded the same way. The 2013 to 2022 archive tape is described as reconstructed point sequences with no capture timestamps. Its `point_source_detail` value is unchanged. The charting endpoints describe the charted corpus by its coverage. Nothing on the wire changed.

## [1.13.74] - 2026-10-26

### Changed
- **The point-by-point page describes the tape by what it holds.** The tape is the ordered score states we hold for a completed match, with coverage declared per match. The model's win probability sits only on rows that were observed live.

## [1.13.73] - 2026-10-26

### Changed
- **Source links point at GitHub again.** The github.com/livetennisapi organisation is public again, so every page, the README and llms.txt link each package's repository on GitHub beside its registry page. The Organization's sameAs names the GitHub org instead of the GitLab mirror.

## [1.13.72] - 2026-10-26

### Added
- **`duplicates_collapsed` on `GET /matches/{matchId}/points`.** How many rows of the page repeated a point the match had already published and were left out. The writer no longer stores such repeats; the count covers rows written before that. `last_seq` still advances past them.

## [1.13.71] - 2026-10-26

### Fixed
- **Every docs page head carries the X (Twitter) card tag.** The 2026-10-25 Ahrefs crawl listed twelve docs pages under "X card missing". The heads already carried the Open Graph tags, so the card tag names the card type and the rest falls back to Open Graph.

## [1.13.70] - 2026-10-23

### Fixed
- **index.html's JSON-LD description is its meta description.** The hub page's `TechArticle` carried a different sentence from its meta tag. The meta text is the one that fits the result-page budget, so the JSON-LD now repeats it. The generator's JSON-LD check covers index.html as well as the generated pages.

## [1.13.69] - 2026-10-23

### Fixed
- **JSON-LD carries raw text, not HTML entities.** The players page's `TechArticle` description read `player&#x27;s` inside its JSON-LD while the meta tag decoded to `player's`: the topic, reference and changelog templates formatted the block with the HTML escaper, and a script element's text is never decoded. Every JSON-LD block is now built as a dict and serialized once with `json.dumps`, `</` escaped as `<\/`. The reference and changelog descriptions in JSON-LD are the same text as their meta descriptions. The generator refuses a page whose JSON-LD does not parse, contains an entity, or whose `TechArticle` description differs from the decoded meta description.

## [1.13.68] - 2026-10-23

### Changed
- **The docs' Organization node matches the apex page's.** Every docs page publishes the same `Organization` as livetennisapi.com: `alternateName` and the ten `sameAs` profiles (RapidAPI, Apify, API.market, Postman, GitLab, PyPI, the two npm packages, the docs site and X). Ahrefs flagged the docs node as incomplete while it carried only the name, url and logo.
- **Titles fit 60 characters and descriptions 110 to 155.** Three topic pages carry a shorter head title than their h1, the authentication page's description says what `GET /usage` is for, and a description the budget cuts no longer ends on a connective. The generator refuses a page outside these budgets, index.html included.

## [1.13.67] - 2026-10-22

### Fixed
- **`/players/{playerId}/stats` keeps a UTC instant as given.** `from` and `to` are compared as instants, and `window` echoes what was applied. An instant inside a repeated daylight-saving hour was read through a local wall clock. `to=2025-10-25T22:30:00Z` came back as 23:30Z with `from` an hour late, `from=22:30Z&to=23:15Z` was refused and the reversed window was accepted. The same ordering applies to `from` and `to` on `GET /matches` and `GET /history/matches`.
- **An omitted `to` is the request instant.** It used to be rounded down to the minute, so a `from` a few seconds earlier answered 400 `bad_date`. Polls without `to` inside one minute still share a cached response, and its `window.to` is the first poll's instant.
- **`freshness.measured.complete` and `serve_return.matches_with_stats` are one judgement.** A deciding match tiebreak written as its points in the stamp and as one game in the served final, or the other way round, is the same finished set. The statistics endpoint compared the totals first and answered `null` one way and `false` the other, while the player aggregate counted the match complete. The field text now says what the judgement is.
- **`PlayerRecentMatch.score.games` are the games the match object publishes.** The recent scores go through the same projection as `GET /matches/{matchId}`, so a deciding match tiebreak the row keeps in `points` is rendered into the deciding-set games slot. Before this, the stored lists were read raw and a match that ended in the breaker showed one set fewer.

## [1.13.66] - 2026-10-22

### Fixed
- **`Player.tour` describes a doubles team the way the API decides it.** A team filed under a circuit of its own carries that circuit. Only a team filed under a level word or nothing falls back to the circuit both its members share, and it is `null` when they disagree or either is unknown. The 1.13.63 text put the fallback first. The field for singles or doubles is the match's `draw`, not its `gender`.
- **Parameter tables show numeric bounds.** Every parameter with a `minimum` or `maximum` now says so next to its default. `/players/{playerId}/stats?last=` reads as 1 to 50, where it used to show only the default of 20.
- **The AI SDK guide says how `check_api_status` detects the plan.** livetennisapi-ai 1.3.0 reads `/usage` and reports the key's own tier, so a FREE key with History access reports as FREE. The BASIC estimate applies only to the fallback probe, used when `/usage` cannot be read.

## [1.13.65] - 2026-10-22

### Changed
- The AI SDK guide now pins livetennisapi-ai 1.3.0, which adds `player_stats` (PRO, with `serve_return` on ULTRA). The guide and llms.txt now say 25 tools, the same set as livetennisapi-mcp 1.6.1.

## [1.13.64] - 2026-10-22

### Changed
- The AI SDK guide now pins livetennisapi-ai 1.2.1. That release fixes `check_api_status` for FREE keys, so the known-issue note and its workaround are gone.

## [1.13.63] - 2026-10-22

### Fixed
- **`serve_return.matches_incomplete` is documented.** The API already returns it. It counts matches whose measured statistics stop short of the final. Those matches are left out of every sum.
- **`serve_return.matches_with_stats` says what it counts.** It counts only matches whose measured statistics reach the final, and only those are summed.
- **`GET /players` documents its 400 response.** A `restated_since` that is not an ISO-8601 instant answers `bad_restated_since` with the `Error` body.
- **`Player.tour` lists the values the API sends.** They are `atp`, `wta` and `null`. The old text described capitalised and level values that have not been served since 2026-09-24.
- **Field tables show nested fields.** Inline objects are spelled out as dotted paths, such as `sets.tiebreaks` and `serve.first_serve_in`. A field typed by a named schema links to that schema's table.
- **Changelog list items keep their continuation lines.** An unindented line under a bullet rendered as a paragraph inside the list. That is invalid HTML.
- **The AI SDK guide states a known issue with FREE keys.** In livetennisapi-ai 1.1.0, `check_api_status` reports a FREE key as unreachable. The guide names the workaround until 1.2.1 is on npm.

## [1.13.62] - 2026-10-22

### Fixed
- **`PlayerRecentMatch.opponent` is nullable.** The endpoint returns `null` when the match row holds no opponent id. The schema said it was always an object.
- **`PlayerRecentMatch.score.games` values are nullable integers.** The per-set lists are passed through from the stored row as `GET /matches/{matchId}` serves them, and nothing on that path coerces the values.
- **`records.last_12_months` now says what window it covers.** It is the 365 days ending at `to`, whatever `from` says. With the default window it equals `overall`.
- **The `/players/{playerId}/stats` 400 response references the `Error` schema.** It names the five codes and says that `bad_surface` and `bad_level` list the accepted values in `allowed`.
- **The `Player` schema gains seven fields the API already returns.** They are `ranking_status`, `ranking_checked_at`, `itf_ranking`, `profile_restated_at`, `profile_version`, `archive_player_id` and `itf_id` (ULTRA only). `GET /players` gains the `restated_since` parameter that `profile_restated_at` points to. Nothing changed on the wire.
- **`llms.txt` and the plans table name the new endpoint.** `/players/{playerId}/stats` is listed under PRO and its `serve_return` block under ULTRA.
- **The players topic page no longer says `/rankings` per-player as-of records are PRO.** The rank-ordered listing is PRO, and the as-of records are ULTRA.

## [1.13.61] - 2026-10-22

### Added
- **`GET /players/{playerId}/stats` (PRO; `serve_return` ULTRA).** One player's record over our own completed singles matches, 2023 onward. The default window is the 365 days ending now, and `?from=`, `?to=`, `?surface=`, `?level=` and `?last=` narrow it. PRO gets `records`: W/L overall, over the last 12 months, and by surface, venue, level and season. It also carries the set-based record (tiebreaks, deciding sets, after winning or losing the first set, comebacks, sets won and lost), withdrawals given and received, and the last N matches with the score turned round to the player. Every count carries its sample size, and a percentage on an empty sample is `null`, not 0. Winners and scores are read the same way the match object publishes them, so this endpoint cannot disagree with `GET /matches/{matchId}`. ULTRA adds `serve_return`, the per-match statistics of `/matches/{matchId}/statistics` summed over the window. Each ratio is published as numerator, denominator and pct, with the number of matches behind it. Below ULTRA the key is absent. A doubles-team id answers 400 `doubles_not_supported`, and a merged or retired id answers 410 as `/players/{playerId}` does. For 1968–2022, `/history/archive/career` remains the endpoint.
- **`height_cm` and `doubles_ranking` on `GET /players/{playerId}`.** Both are on the single-player read only, on paid tiers, and null on a FREE key. `height_cm` comes from the results archive's record of the same person and is never inferred. `doubles_ranking` is `{rank, points, observed_on}`, the current position on the official ATP/WTA doubles table. It is null when the player is off the table or was last seen there more than 21 days ago. It is never copied into `ranking`, which stays the singles position. Nothing existing changed type or meaning.

### Changed
- **The licence is named by its SPDX identifier.** `info.license` now carries `identifier: MIT` in place of a URL. The old URL pointed at a GitHub page that no longer loads. No endpoint, field or type changed.

## [1.13.60] - 2026-10-03

### Added
- **The hosted MCP endpoint, which this reference had never mentioned.** A remote
Streamable HTTP server has run at `https://mcp.livetennisapi.com/mcp` for weeks. The only MCP
line here named the self-run package, `npx livetennisapi-mcp`. A reader who wanted an LLM
agent over this API was therefore told to install and host one. The string `mcp.livetennisapi.com`
appeared zero times in the reference, zero times in `llms.txt` and zero times in the README.
An engineer evaluating the API found the endpoint by going looking for it, which is what
prompted this. A new **MCP server** section now sets the hosted and self-run routes side by
side. The client-libraries table, `llms.txt` and the README name the endpoint too.
Everything in the section was read off the live server on 2026-10-03, not taken from a
release note. `initialize` reports `serverInfo` version **1.5.0**. `tools/list` returns
**24** tools, set-identical to the 24 the section lists by name. Both documented auth headers
were called and both work: `Authorization: Bearer twjp_...` and `X-API-Key: twjp_...`. The
rate headers read `limit=300` on a key and `limit=60` without one. The section states both,
and states that the caller's own plan limit still applies underneath. That second sentence is
load-bearing. The hosted cap sits above a free key's 30 a minute, so publishing it alone
would read as a quota raise. With no key at all only `check_api_status` answers, and it
returns the free-key URL. `GET /mcp` answers 405 `"use POST"`, so the section says POST only.
`GET /health` reports the running version. Every plan reaches MCP, free keys included, and
each tool reaches exactly what that plan reaches. No price is quoted anywhere, because the
endpoint takes the key a customer already has. No field, parameter or type changed, and no
endpoint of the REST API changed.

## [1.13.59] - 2026-10-02

### Added
- **`?is_qualifying=` on `/matches`, `/history/matches` and `/fixtures`, and `?gender=` documented on the same three.** The `is_qualifying` field has been published on every match and fixture since 2026-08-12 and this reference already called it "the only field that separates a qualifying draw from the main draw" and told callers to "filter accordingly" — while the parameter they would reach for did not exist and was accepted and ignored. Measured on prod before the change: `/matches?status=completed&limit=50` returned the same fifty ids under `is_qualifying=true`, `is_qualifying=false` and no filter at all, every one of the fifty rows carrying `is_qualifying: false`, while the `?draw=` control changed the page. The filter is applied in SQL before the page limit on `status=live`, `upcoming`, `completed` and `cancelled` and on the archive listing, so a deep crawl can page a single draw rather than filtering a full corpus client-side. It is **three-valued like the field**: a row whose flag is `null` matches neither `true` nor `false` and is returned only when the filter is omitted, because returning it under `false` would assert "main draw" on the strength of nothing. Coverage, measured 2026-10-02 over completed matches: the flag is stated on **98.9%** of the last thirty days and **98.3%** of 2026 outside the UTR circuit, which is where almost all unstated rows are (1,695 of the 1,831 in the last thirty days). Anything other than true/false is a 400 `bad_is_qualifying`. Asked for by a customer splitting qualifying from main draw for a match-prediction model. `?gender=men|women` has worked on the match and archive listings since 2026-09-09 and was never documented here; it is now, with the same null contract — a mixed-doubles or team-tie row matches neither value. No field or type changed.

### Fixed
- **`?gender=` was accepted and ignored on `/matches?status=live` and `?status=upcoming`.** Those two statuses are served from a short-lived slate cache keyed only on the status, and the gate that decides whether a request may use it never learned about `gender`, so a filtered request was answered with the whole slate under a 200. Measured on prod before the fix: `status=live` returned the same twenty-five rows for `gender=men`, `gender=women` and no filter — six of them women's matches and seven with no gender stated — and `status=upcoming` the same sixty rows of a hundred and forty-three under every value. `status=completed` and `status=cancelled` are not cached and answered correctly throughout (sixty of sixty, pure), so the filter itself was never wrong: the request did not reach it. The live listing is polled continuously, so the cache was effectively always warm and the filter was dropped on every call rather than occasionally. Present from 2026-09-09 to 2026-10-02. Callers who filtered the live or upcoming slate by gender and trusted the result were served the unfiltered slate and should re-read anything derived from it; every row carried a correct `gender` field throughout, so a client that filtered on the field rather than the parameter was unaffected.

## [1.13.58] - 2026-10-01

### Changed
- **The archived tape's accept clock now begins 2026-08-11, six weeks earlier than 1.13.57 published, because the missing values were recovered rather than written off.** 1.13.57 measured the boundary honestly at 2026-09-23, the day `history_archived_scores.content_changed_at` landed as a catalogue-only column with no backfill. What that measurement did not say is that the values were still reachable: for every archive row copied before the column existed, the live row it was copied from may still be inside the 90-day retention, and that row holds the value the archiver would itself have written. A backfill carried them across on 2026-10-01 in six bounded tranches, **1,413,471 accept clocks and 1,393,458 accept counters, inside 1,538,176 rows over 14,491 matches**, and left `fillable=0`. Nothing is derived, rounded or taken from a neighbouring row, and a row whose live row had already been trimmed stays null for good. Measured after the run: the archive carries the clock on **100.0% of every day from 2026-08-11 to 2026-10-01**, 92.5% of 2026-08-10 (the live column's own first instant is `2026-08-10T08:07:42Z`) and 0.0% of every day before it, which is **1,721,102 of 4,663,181** archived observed rows against 307,631 before. `HistoryTapeRow.sequence`, the accept counter, has its own later floor because `live_scores.match_seq` landed after the clock: nothing to 2026-08-13, 68.2% of 08-14, 99.3% of 08-15, then 95.9% or more of every day from **2026-08-16** and 100% from 2026-09-01. Two boundaries, not one. `received_at` could not move at all and the reference now says so: its live column landed 2026-09-24, a day AFTER the archive column, so every live row carrying an arrival clock was archived with it and the recoverable count is zero. Wire-verified both sides: match 2168 (26 April 2026), before the boundary, still answers 131 observed rows with `timestamp` on all 131 and `accepted_at` on none; match 189679's archived copy carried the clock on 0 of its 171 observed rows before the run and on 171 of 171 after it. The practical consequence for a timing study is that the clock no longer disappears when a match ages out of live retention. No field, endpoint or type changed.

## [1.13.57] - 2026-10-01

### Fixed
- **`HistoryTapeRow.accepted_at` was documented as covering the whole observed corpus, and on an archived tape it begins 2026-09-23.** The field is the one this reference tells a timing study to use, and its description read "It rides the whole observed corpus, so a study that spans 2026-09-24 must use this one and not `received_at`", while `received_at` said "THIS CLOCK HAS A START DATE AND THE OTHER TWO DO NOT". Both sentences were wrong about `accepted_at`. Measured over the whole archived observed corpus: **307,512 of 4,659,024 rows carry it**, which is 0.0% of every month to August 2026 (286 rows in all of August), 27.3% of September and 100% of October. Wire-verified on match 2168 (26 April 2026), answered with `meta.from_archive: true`: 131 observed rows, `timestamp` on all 131 and `accepted_at` on none. The measurement quoted in 1.13.5x — match 189679, `accepted_at` on all 171 observed rows — is correct and does not generalise, because that match is still inside live retention and is answered from its live rows (`from_archive: false`); its own archived copy carries the clock on **0 of 367** rows. So coverage depends on which copy answers the read, `meta.from_archive` is how you tell, and a null here is a boundary of the record rather than a missing value. `timestamp` is the only one of the three clocks with no start date. Found while answering a customer who asked for "a timestamp precise enough to line up with exchange quotes" — the exact question the wrong sentence was there to answer. No field, endpoint or type changed.

## [1.13.56] - 2026-10-01

### Fixed
- **An exact player name that sat inside a longer name could not be asked about on any of the three name endpoints.** Every name lookup is a substring match, so there was no way to say "exactly this one", and a person whose name is a prefix of somebody else's was unreachable: `GET /h2h?p1=Carlos%20Alcaraz` answered `400 ambiguous_name` listing `Carlos Alcaraz` and `Carlos Alcaraz Gonzalez`, with no string that could pick between them. Measured on the live roster and corpus: **14 of the 1,177 ranked players** on `/h2h`, **21 of 1,500** distinct archive names on `/history/archive/career` and **4 of 1,739** charted names on `/charting/players`, the men's world #2 and #3 among them. Passing a name exactly now selects that person on all three. A name given in part is still a fragment and still refuses with the candidate list, so `Sinner` continues to list Jannik and Martin rather than guessing, and a single name charted under both genders on `/charting/players` still needs `gender`. The refusal also reports the candidates it would have shown before the exact match was applied, so a hint never gets shorter than it was. Verified on the wire: Alcaraz against Sinner returns 18 meetings 11-7 with the surface split and the ULTRA aggregates. No field, endpoint, parameter or error code changed.

## [1.13.55] - 2026-09-29

### Fixed
- **ITF World Tennis Tour doubles began stating `outcome`, and the reference still said no doubles draw carries either field.** The 1.13.42 note measured 454 completed doubles matches and found no tagged row. That was true when it was written. The first doubles row carried a tag on 2026-09-23, and by 2026-09-29 `GET /matches/{id}/points` published `outcome` on **104 of 596** completed ITF doubles matches, 17%, against **0 of 371** for the ATP, WTA and Challenger doubles draws in the same window. The vocabulary is ace and double fault, as on the ITF singles draws. `serve` is still unstated on every doubles draw, measured 0, and that sentence is unchanged. The cause sat before the tagger: a dedup change let a doubles fixture be adopted and oriented by its member sets instead of being refused, so the ITF per-point join reached rows it had never been able to match. 17% falls between "almost none" and "a clear majority", so the description states it as a measured fraction and sends the reader to `enrichment` per match instead of to the draw. WTA main-tour qualifying has carried that treatment since 1.13.42. Found by the every-sweep tag-coverage check. No field, endpoint or behaviour changed.

## [1.13.54] - 2026-09-28
### Added
- **The two broadcast surfaces, live since 2026-09-24 and documented nowhere a customer could read.** `GET /broadcast/match/{matchId}` and `GET /broadcast/live` have served every ULTRA key for four days and appeared in no published reference: the write-up went into the tennis repository, which nothing serves. Both are now specified, with the 54-field `BroadcastObject` schema in the same order the API returns it, verified field by field against a live response rather than transcribed from the source. The object exists because a graphics template binds each field to a fixed path, so three properties are contractual rather than incidental and are documented as such: it is FLAT, every key is PRESENT on every read (`null`, never missing — a missing key breaks a binding), and the score is already in DISPLAY form (`p1_points` reads `"40"` or `"AD"`, `set_line` is one string, each set has its own column). It is a projection of what the API already publishes plus the break-, set- and match-point flags the scoring pipeline derives; nothing in it is a new fact and nothing is guessed.
- **The 1 Hz polling contract, which is the part a live scoreboard gets wrong.** Every response carries a strong `ETag` and `Cache-Control: no-cache, max-age=1`, so `If-None-Match` turns an unchanged state into a 304 with no body; ULTRA's 600-a-minute burst window means ten single-match pollers at 1 Hz fit on one key, and `/broadcast/live` stays one request however many matches are live. A new state is detected on `sequence`, never on `served_at`, which changes on every read — stated on both routes because polling on `served_at` is the mistake that looks like it works.

## [1.13.53] - 2026-09-26
### Added
- **The tape now publishes the accept counter the withdrawal ledger points at.** `GET /matches/{matchId}/withdrawals` tells you a `sequence` was withdrawn and to resume from `replaced_by_sequence`, and until today no served history-tape row carried that number, so the pointer named a row nothing identified. `HistoryTapeRow.sequence` is the same per-match accept counter as `Score.sequence` on a live read. Because a withdrawn state never enters the record at all, a withdrawal now reads as a GAP in the tape's run of counters, which is what makes "resume from the predecessor" resolvable against the served history. Reported by an Ultra customer who verified three withdrawal records against the tape and wrote that "the history rows lack sequence IDs, so these responses alone cannot reconstruct exactly what a live client received". Null, never fabricated, on a row archived before 2026-09-26 (the archive did not keep the counter, so it died with the live row at retention) and on the pre-2023 archive tape, which has no such counter. Unlike `accepted_at` and `received_at` it is NOT null on a reconstructed row: a counter is a fact about our own accept order.

### Fixed
- **`Score.sequence` said the tape does not carry it, and the stated reason was the gap.** The description read "absent on history-tape rows, which are already served in order". Being served in order does not resolve a `replaced_by_sequence`, which is a pointer at a counter rather than a position in a list. Corrected, and it now points at `HistoryTapeRow.sequence`.

## [1.13.52] - 2026-09-25
### Added
- **The tape's two accept clocks are published.** `HistoryTapeRow.accepted_at` and `HistoryTapeRow.received_at` have ridden every observed row of `GET /history/matches/{matchId}` since 2026-09-24 and were documented nowhere, so a customer doing timing research on a tape had no published field to read. `accepted_at` is the instant our arbiter accepted the state, stamped once and never refreshed, which is the clock to difference against: `timestamp` starts equal to it and is then refreshed while the owning source keeps re-asserting the unchanged state, so on most raw rows `timestamp` is a later re-assertion instant (on match 189679, 164 of its 171 observed rows carry a `timestamp` more than a second after `accepted_at`). `received_at` is the instant the state reached our edge before arbitration, so `accepted_at` minus `received_at` is our own arbitration step. Neither figure is a claim about speed before our edge and neither is the court's clock. Both are null on every reconstructed row, which never had a clock.
- **The arrival clock's start date, which is the part that bites.** `received_at` is stamped only as a state arrives, so it can never be filled in afterwards. The earliest one we hold is `2026-09-24T02:00:26Z`; on every observed row accepted before that instant it is null while `timestamp` and `accepted_at` are populated. A study that spans the boundary has to read `accepted_at`, which rides the whole observed corpus. Measured on match 189679 (12 September) after a Basic customer reported it: 171 observed rows, `accepted_at` on all 171, `received_at` on none.
- **What `server` guarantees on a tiebreak row, and what it does not.** Tiebreak rows are never settled on either sequence. The server genuinely changes during a breaker, so there is no constant to take a majority of, and the field is the source's own assertion carried through. Where a breaker's rows skip points the rotation cannot be reconstructed from what is served: you have the server of a state, not of a numbered point, and `meta.points.transitions_legal` against `transitions_total` tells you whether that happened. On the set roll-up row carrying `tiebreak_final`, `server` is the value of that committed set-end state and is NOT a preserved copy of the final breaker point's server. Reported by a Basic customer who could not reconcile 21 tiebreak transitions against the standard rotation and was right not to.

### Fixed
- **`Score.accepted_at` said "absent on history-tape rows".** It has been present on them since 2026-09-24, so the description had been wrong for a day, on the one field a timing study is told to use. Corrected, and the tape row now documents its own copy.

## [1.13.51] - 2026-09-25
### Added
- **The `score_withdrawn` frame is documented on the push feed page, where a streaming consumer looks for it.** 1.13.50 put the record and the frame's fields on the score read and in the schema list, and the frame is a STREAM artifact: it arrives on the same channel as the `score` frame it retracts. `GET /ws-token` now carries the frame itself, the reason it exists (the feed publishes every accepted state and runs no trust deference, while the score read runs the legality gate and can serve an older state), what each `kind` asks you to do, and the three reads that recover a judgement you were offline for. No spec surface changed.

## [1.13.50] - 2026-09-25
### Added
- **A withdrawn score state is now recoverable, and `GET /matches/{matchId}/withdrawals` serves the record.** The `verdict` object has told a stream consumer since 2026-09-23 that a state it holds was taken back, but it is recomputed on every read over the newest state, so it returned null again as soon as the next state was accepted. In a live match that is seconds. A consumer that disconnected and missed the `score_withdrawn` frame had no way back to it: the publisher's duplicate ledgers live inside the publishing process, and nothing else recorded the judgement. Every withdrawal is now written down when the judgement is made, before the frame goes out. Three reads use it. `GET /matches/{matchId}/withdrawals` (ULTRA, the tier that receives the frame) returns every refused `sequence` on a match, oldest first, each with `kind`, `reason`, `withdrawn_at`, `published_at`, the `sequence` served in its place, and the frame exactly as the feed sent it. `GET /matches?withdrawn_since=<instant>` lists the match ids with a withdrawal since then, with a count per match, so a consumer coming back after a gap knows which matches to ask about. And `?sequence=N` on `GET /matches/{matchId}/score` makes `verdict` answer for the one sequence you hold, even after later states have landed. Records are kept 90 days from the withdrawal.
- **The `score_withdrawn` frame's own fields are published for the first time.** `type`, `match_id`, `kind`, `superseded_sequence`, `reason`, `safe_to_resume`, `ts` and `published_at`. It carries NO replacement score and no new sequence, which is the question a customer had to ask us: the state to resume from is the one on the next `score` frame, or on a fresh `GET /matches/{matchId}/score`, and the sequence served in the refused state's place is on the withdrawal record rather than on the frame. `ts` is when the judgement was made, `published_at` when the frame was handed to the feed.

### Changed
- **Only a discarded withdrawal is re-asserted by `?sequence=`.** A `deferred` state may since have been corroborated and a `withheld` read described that moment's scan, so neither answers from the record; a verdict the read produces itself always wins, because it describes the state actually being served. `?sequence=` changes `verdict` and nothing else on the object. A non-integer is `400 bad_sequence` rather than an accepted-and-ignored filter, because a silently dropped lookup would read as "not withdrawn". `?withdrawn_since=` likewise takes only `limit` and `offset` beside it: any match filter, `status` or `updated_since` alongside it is `400 bad_withdrawn_since`.

## [1.13.49] - 2026-09-24
### Fixed
- **The tournament catalogue takes `?tier=`, which it had been accepting and ignoring.** `GET /tournaments` publishes each row's `tier` and `tier_source`, and the two match listings have filtered on the same vocabulary since 1.13.28. The catalogue did not: `?tier=atp_500`, `?tier=laver_cup` and an outright invalid value each returned the entire 10,302-row catalogue under a 200, byte-identical to no filter at all, because the level was attached to a page after it had already been selected. It now selects. The one difference from the match listings is the season, and it is stated on the parameter: a catalogue row has no season of its own, so `?tier=` here reads the CURRENT season, the same season the row's own `tier` field reports, while on `/matches` and `/history/matches` it reads each match's own season. A tournament with no row for the current season matches no value. An invalid value is now a 400 `bad_tier` carrying the vocabulary, as it always was elsewhere.

## [1.13.48] - 2026-09-24
### Fixed
- **`tiebreak_final` on the history tape row is documented for the first time, and the page-first rule the reference stated is no longer true.** A PRO customer wired a bot to the closing score and reported that match 195134 served a `tiebreaks` array of `{p1: 2, p2: 7}` while no tape row carried `tiebreak_final`, and that it stayed that way on every later read. Two things were wrong here. The field had never appeared in this reference on `HistoryTapeRow` at all, though it is served on `GET /history/matches/{matchId}` and a customer had been pointed at it in writing; it is now described beside `is_tiebreak`. And the `MatchPoints` text said a page that *starts* on a roll-up row "has no previous row to read and uses the recorded finals alone", which was true when written and is not true now: since 2026-09-24 such a page reads the one row before it, so the value does not depend on where the page was cut. Both endpoints resolve the score the same way and agree with the response's own `tiebreaks` array.
- **The row that closes a tiebreak set carries the score whichever row the set counter moves on.** The tape's set counter lags the games array by a row: the row that took 195134's first set to 6-7 still read `sets` `[0, 0]`, and the counter reached `[0, 1]` on the row after it. The stamp only fired when the counter grew on that same row, so a set whose counter lagged was never stamped, and nothing revisits a tape. The games on the row now decide it, judged by the tournament's own set test so the Next Gen first-to-4 format is read by its own rule. Measured on the live endpoint before the change: of 9 live matches whose `tiebreaks` array stated a final, 2 carried it on no row, both first-set breakers.

## [1.13.47] - 2026-09-24
### Changed
- **A set completion that does not end the match is assigned a `sequence` only once confirmed.** Live since 2026-09-24 and stated here for the first time. A live scoring display can render the set-ending frame ON set point, before the point is decided, and step back when the point is not won; a customer measured exactly that twice. A rise in `sets` that does not end the match, arriving while the state we hold is set point for the side that would gain the set, is now held until the same source keeps presenting it for 10 s or more, a source at least as trusted presents it, or the same source shows play continuing inside the new set. The unconfirmed frame is never stored, so no `sequence` ever carries it and nothing is published as provisional — a `sequence` that carries a set completion is one that met the rule. Until then `GET /matches/{matchId}/score`, the push feed and the WebSocket all keep serving the set-point state; a frame nobody confirms within 120 s is discarded. A set completion that **ends** the match is exempt and follows the completion rules instead. Measured over the 30 days to 2026-09-24: a median 10 s added between the point and the published set-end, and on a feed that does not re-present states the set-end lands with the first point of the next set (90th percentile 133 s). It does not cover a set genuinely won and then corrected on court, which can still be published and rewound — read `corroborated` beside it, and `verdict` says so when a state is taken back.

## [1.13.46] - 2026-09-24
### Added
- **`corroborated` and `corroborated_age_seconds` on the Score: has an independent source vouched for THIS EXACT state?** Raised by a customer who acted on a completed set that was taken back seconds later. `corroborated` is `true` when a source other than the one that wrote the state has since presented us the same state, `false` when none has — including a brand-new state nobody has had a chance to agree with yet — and `null` on the archive fallback of a retention-trimmed completed match, where `age_seconds` and `sources_count` are null too. `corroborated_age_seconds` is the seconds since that vouch, null when there is none. **This is the field to gate a set-end on.** `sources_count` and `changing_sources_count` are window measures over the match and say nothing about the state in front of you, so a set completion that only one source has announced can sit beside a perfectly healthy count — and a set-end is the one state whose correction changes a result rather than a number. It is evidence, not proof: a vouched state can still be corrected, so compare `corroborated_age_seconds` with `age_seconds` and treat a vouch younger than the state it vouches for as the weaker signal it is. When a state is taken back the `sequence` goes down and `verdict` says so. Present wherever `sources_count` is; a yes/no, never a name.
- **`changing_sources_count` on the Score is documented.** Live since 2026-09-24 and absent from this reference. How many distinct sources CHANGED the score in the last 300 seconds, counted on the content clock alone, so a source re-asserting an unchanged state is not counted — the difference from `sources_count`, which a feed stuck re-sending its last state holds at 1 for as long as the echo lasts while this reads 0. The window is wider on purpose: a point lands every 30-60 s and a changeover is about 90 s. A cross-confirmation is agreement, not a change, so this can read below `sources_count` and never above it.

## [1.13.45] - 2026-09-24
### Added
- **`GET /history/incidents` and `GET /history/incidents/{incidentId}/matches` are documented for the first time.** Both have been live and neither appeared anywhere in this reference, so the register a customer is meant to reconcile against could not be found from the documentation. `/history/incidents` returns the published data-quality incidents, oldest window first, each with its `window_utc` (start, end and the `basis` it was read from), `rule_before`, `rule_after`, `defect`, `affected_surfaces`, `how_to_tell`, `corrections` and `matches`. The register is part of a release and is not inferred at read time, so a record does not change between releases. `/history/incidents/{incidentId}/matches` streams one row per affected match as JSONL, or CSV with `?format=csv`, with the columns `incident_id`, `match_id`, `tournament`, `tour`, `round`, `draw_stage`, `scheduled_time`, `affected_field`, `served` and `expected`. A match whose derivation would be a guess is left out and the incident's `matches.note` says which, so the export is exact rather than complete. Measured on the live API 2026-09-24: five incidents across the kinds `pricing_rule`, `version_stamp`, `field_orientation` and `field_repair`.
- **The `verdict` object on the Score is documented.** Live since 2026-09-23 and absent from this reference. It is null on an ordinary read. When the legality gate refuses a state a stream has already published, it carries `kind` (`withdrawn`, `deferred` or `withheld`), `superseded_sequence` (the `sequence` a stream consumer is holding), `reason` and `safe_to_resume`, which is true exactly when `kind` is `withdrawn`. The push feed, the WebSocket and webhooks announce the same judgement as a `score_withdrawn` frame naming the same sequence, so a stream consumer learns a state was taken back without polling. `GET /matches/{matchId}/score` now names the field and points at the incident register.

No field, endpoint or behaviour changed by this release; both were already served.

## [1.13.44] - 2026-09-23

- **`GET /matches/{matchId}/points`: the row that closes a tiebreak set now carries `tiebreak_final`, and the reference did not say so.** Raised by a Pro customer running trading bots, who reported that the tape stops one point short of every tiebreak and that a field filling once a day was no use to a decision taken while the match is live. A tiebreak's last point is carried, like every set-winning point, by the set roll-up row (`tiebreak` false, the set banked 7-6, `score` 0-0), and that row never stated the breaker's score at closure. It now carries `tiebreak_final: [p1, p2]` in our player order, e.g. `[7, 5]`. Exact when the previous row is the decided score or one point from it, so it is derived from the stream itself and is present as soon as the set closes; otherwise taken from the match's recorded tiebreak finals, the same finals `GET /history/matches/{matchId}` publishes as `tiebreaks`; `null` when neither can state it, never guessed. Absent on every other row, including the breaker rows. A page that *starts* on a roll-up row has no previous row to read and uses the recorded finals alone. Measured at the endpoint over the 30 hours to 2026-09-23 20:30Z: 60 completed matches held 67 tiebreak sets and 36 of them served a closing score, only 7 of those matches having a recorded final at the time. Documentation of an already-served field; no behaviour changed by this release.

## [1.13.43] - 2026-09-23
### Fixed
- **The reference said a FREE key is refused the history endpoints outright. It is not, and has not been since 2026-08-07: a FREE key is served 20 history calls per calendar month.** Three separate statements carried the wrong rule — the FREE tier summary ("No historical results"), the `/matches` description ("requires BASIC ... and returns `403 upgrade_required` on a FREE key"), and the `status` parameter. Measured on the live API 2026-09-23 with a fresh FREE key: `GET /history/matches` answered `200` and kept answering until the monthly allowance was spent, after which it answered `403 upgrade_required` carrying `free_history_taste: "used"` and the detail "your 20 free history calls this month are used". A reader planning against the old text would have concluded the endpoints were closed to them and either bought a tier they did not yet need or abandoned the evaluation; a reader who tried anyway got a `200` the reference said was impossible and could not tell an allowance from a private grant. `/history/matches`, `/history/coverage`, `status=completed` on `/matches` and the FREE tier summary now all state the allowance and the refusal that follows it.

No field, endpoint or behaviour changed; every correction is to a description.

## [1.13.42] - 2026-09-23
### Fixed
- **Every per-point coverage count in this reference was measured in our own tables and published as though it described the API. It did not, and the gap is large.** `GET /matches/{id}/points` serves a COMPLETED match's stored per-point stream only while that stream passes our quality bar. Where it does not, the endpoint serves a measured-complete RECONSTRUCTION instead, and a reconstruction carries no clock and no `serve` / `outcome` tags at all. So the share of matches whose tags a reader can fetch is lower, sometimes far lower, than the share of matches a source tagged. Re-measured 2026-09-23 on what the endpoint publishes, beside what the previous text claimed: **Davis Cup World Group `serve` 2 of 22 (published as 22 of 22), World Group I 1 of 42 (published as 41 of 42)**; WTA qualifying `serve` **18 of 48** (published as 48 of 48); ATP Challenger qualifying `serve` **137 of 197** (195 of 197) and `outcome` **134 of 197** (191 of 197); WTA 125 qualifying `serve` **47 of 63** (61 of 63) and `outcome` **30 of 63** (24 of 63); ITF qualifying `outcome` **181 of 215** men's and **142 of 176** women's (189 of 209, 143 of 168); WTA main-tour qualifying `outcome` **5 of 48**, against 47 of 88 in the same events' main draws (published as 3 of 48 against 82 of 88). Both descriptions now state which layer they count and name `basis` as the per-response answer.
- `enrichment` per match was correct throughout, on every one of these matches, and `basis` has always named which sequence you were given. Only the prose was wrong.

No field, endpoint or behaviour changed; every correction is to a description.

## [1.13.41] - 2026-09-22
### Fixed
- **The `outcome` description named the wrong tour as the qualifying gap, and it was wrong in both directions.** It read "Qualifying draws follow their own tour, with one gap: ... Challenger (men) qualifying states no outcome at all." Measured 2026-09-22 over completed matches carrying a per-point stream since 2026-09-12, **ATP Challenger qualifying states `outcome` on 191 of 197 matches, with the full five-value vocabulary** (6,881 unforced errors, 4,275 winners, 4,267 forced errors, 1,026 aces, 774 double faults) — a reader who segregated a corpus on that sentence discarded the single richest qualifying population in the product. The gap is on the **WTA main tour**, which the old sentence implicitly cleared: WTA qualifying states `outcome` on **3 of 48**, against 82 of 88 in the same events' main draws. ITF qualifying is unchanged in direction (189 of 209 men's, 143 of 168 women's) and WTA 125 qualifying is partial (24 of 63). `enrichment` per match was correct on every one of these matches throughout — only the prose was wrong, and the prose is what a corpus is planned from.
- **`tour: challenger` pools two populations with different `outcome` coverage, and the reference described only one of them.** It read "Challenger: all five". That is true of ATP Challenger (`tier: challenger_50` … `challenger_175`): 252 of 255 completed main-draw matches with a stream carry the full five. It is not true of the WTA 125 events, which are also served as `tour: challenger` (`tier: wta_125`) and state **ace and double fault only** — 137 of 141 main-draw matches carry `outcome`, none of them a winner, forced error or unforced error. Read `tier`, not `tour`, to tell the two apart. Both descriptions now say so.
- **The `serve` qualifying denominators are re-measured** (WTA qualifying 48 of 48, ATP Challenger qualifying 195 of 197, WTA 125 qualifying 61 of 63) and name the populations by `tier` rather than by "Challenger (men)" / "Challenger (women)", which the served fields do not distinguish.

No field, endpoint or behaviour changed; every correction is to a description.

## [1.13.40] - 2026-09-22
### Added
- **`tier` and `tier_source` on every match and tournament object, with `?tier=` on `GET /matches` and `GET /history/matches`.** `tier` is the level the tournament was played at in the season of the match — the official category as the tour publishes it — and answers the question `category` cannot: is this a WTA 125, an ITF W35 or a Challenger 75? The vocabulary is closed: `grand_slam`; the ATP levels (`atp_finals`, `atp_1000`, `atp_500`, `atp_250`, `next_gen_finals`); the WTA levels (`wta_finals`, `wta_elite_trophy`, `wta_1000`, `wta_500`, `wta_250`, `wta_125`); `challenger_175` … `challenger_50`; the ITF World Tennis Tour categories (`itf_m15`, `itf_m25`, `itf_w15` … `itf_w100`, with the 2023 women's categories kept as printed that season); the team events (`united_cup`, `davis_cup`, `bjk_cup`, `laver_cup`, `olympics`); `juniors`; `utr`; `exhibition`; or `null` — nothing we hold names the level, never guessed. The tier is per season and it moves under one `tournament_id`: Dallas was `atp_250` in 2023 and 2024 and `atp_500` from 2025, so a 2024 Dallas match reads `atp_250` and a 2025 one `atp_500` under the same id. A match's tier is resolved by the calendar year of its `scheduled_time`, never copied from the tournament row; `/tournaments` rows carry the current season's, null when this season's calendar does not list the event. `tier_source` says how the level was established — `calendar` (the official per-season tour calendar), `name` (an unambiguous name rule: the ITF category is in the event's official name, team and UTR events are named as such), `wikipedia` (the season's schedule page, only where the official calendar could not state the level for that season), `resolver` (resolved after the seed dataset by the same rules) — and is null exactly when `tier` is null. The 2023–2026 seasons were verified event by event against the official calendars (99.1% of tournament-seasons resolved; the rest deliberately null). `?tier=` takes comma-separated exact values, read from the same per-season table so filter and field cannot disagree; a null tier matches no value; an unknown value is a `400 bad_tier` with the offending values in `bad` and the full vocabulary in `allowed`. `category` is unchanged and remains the coarse class.
- **A correction to a published result is signalled, never a silent edit: `basis: restatement` on the status history, `result_restated_at` / `result_version` on every match object, and `?restated_since=` on `GET /history/matches`.** Raised by a licensed results customer settling off our results. Once a match has been published as `completed` (or as a cancelled walkover with a winner), any later change to `status`, `event_status`, `winner` or the final score is appended to `GET /matches/{matchId}/status-history` as a new row with `basis: restatement`, at the instant we made the change: `status` / `event_status` carry before and after as usual (the same value twice when only the winner or the score moved) and `score` is the result after the correction. This holds for every path that can change a result — a source's late final, a second authority's correction, an operator's repair, a completion reopened and re-closed — because it is enforced where the result is written, not by each path remembering to say so; a re-assertion of the same result, or a change to points alone, writes nothing. `result_restated_at` is the instant of the newest such row (null while the result stands as first published); `result_version` is `1` plus the number of corrections — record it with the result you settle on, and a higher number on re-read means the one you hold was superseded. `?restated_since=<ISO instant>` keeps only the matches corrected after that instant — the poll to run after each settlement pass; a `Z` or an offset, a naive value read as UTC, and a bare date refused as `400 bad_restated_since`, because a day is not an instant. Rows with this basis exist from 2026-09-22; earlier corrections were not signalled and nothing is reconstructed for them.
- **`winner` on every row of every history tape: who won the point that produced the row.** Raised by a modelling customer initialising serve states from the tape — `server` and `serve` were stated per row, and the third fact a model needs was only implicit in the score step. `winner` (`1` | `2` | null) is judged from the score step between the row and the previous served row (the previous raw row on the raw sequence, the previous clean row under `?sequence=clean`), by the same rule the completeness ledger counts a legal transition with — and from nothing else: never the serve, the server, the outcome tag or the pattern of play. Null on the first row and wherever the step is not one attributable point: a re-sent row, a set opener, a backward correction, a multi-game jump. A step whose games total rises by exactly one attributes to the side whose count rose — the game point was theirs — whatever in-game points the step skipped, a missed poll or a game withheld whole (`meta.points.games_withheld`). Present on the raw and clean sequences, on `?points=complete` reads and on the pre-2023 archive tape; equal to `point_winner` wherever that older key is present, which is kept unchanged for existing readers. Derived once per response, never stored.
- **`schema_version` on the packages listing, and bulk tape rows carry the enriched tape.** Under `schema_version` 2 a `kind=tape` JSONL line is exactly what `GET /history/matches/{matchId}` returns for that match on its default basis, produced by the same code — the same rows with `origin`, `serve`, `outcome` and `winner` beside the score columns, and the full `meta` (`enrichment`, `reconstructed_at`, `observed_span`, `meta.points` where served) — so a model reads its serve states from the bulk file just as it would from the endpoint; the CSV appends `origin`, `serve`, `outcome`, `winner` after `danger`, in that order, and its column order grows only at the end. `1` is the shape every month built before 22 September 2026 carries: score columns only, no `meta.enrichment`, and a CSV that ends at `danger`. Months built before that date keep shape `1` until they are rebuilt — newest month first, then backwards, `built_at` and `sha256` moving as each flips — so check the manifest rather than assuming; a consumer that needs the enriched fields should require `schema_version >= 2` and, for a month still at `1`, read the per-match endpoint for the matches it needs. `null` on the non-tape kinds.

### Changed
- **A completed match on the tours with a complete per-point record is re-joined after the match against that complete sequence.** ATP 250/500/1000, ATP Challenger and WTA 1000/500/250/125: the live join paired `serve` / `outcome` onto points as they were captured, so a point tagged after our capture went untagged. A completed match is now re-joined against the complete sequence by the same exact-state rule, and its serve/outcome coverage exceeds what was captured live. The late tags arrive as `point_update` frames and `tagged_at` revisions like any other — collect them with `?changed_since=`. Nothing is inferred; a point that is never stated stays null.
- **The pre-2023 archive tape no longer claims `point_winner` is null throughout a per-game tape.** On a per-game tape (556 matches, 555 of them 2013) consecutive rows differ by a whole game, and the reference said no point was attributable there. Each row in fact reads the side whose game count rose — the game point was theirs — and says nothing about the game's other points; `winner` reads the same. No field changed shape or value.

## [1.13.39] - 2026-09-22
### Changed
- **`is_qualifying` states the one case where a round label DOES decide the draw.** The field said it is "never inferred from the round label", which is the right instinct and slightly too strong: main-draw vocabulary (`Semi-finals`, `Final`) is indeed never read that way, but a round label that itself reads `Qualification Round 1` is STATING the draw, and it reads `true` — a `false` beside such a round is a payload contradicting itself rather than asserting main draw. Three matches (Chengdu, 22 Sep) were briefly served `is_qualifying: false` with `round_code: "Q1"` beside them and were repaired the same morning. Readers segregating a corpus by draw need to know which way that conflict resolves. No field changed shape or type.

## [1.13.38] - 2026-09-22
### Changed
- **`GET /markets` states that the scope is MATCH-WINNER ONLY, and returns at most one market.** A prospect asked whether the odds endpoints carry game spreads / handicaps (`A -3.5 @ 1.90`) in addition to match-winner prices. Every description in this reference already said "match-winner market", but nowhere said what that EXCLUDES, and the endpoint's own summary said "market(s)". Both are now explicit: no handicaps or game spreads, no totals, no set-winner books, no per-game or per-set derivative; `data` holds at most one object and `meta.count` is 0 when nothing is mapped. Venues do list tennis derivatives beside the match-winner book and this API publishes none of them — a derivative is refused at the mapping step. No field changed shape or value.

## [1.13.37] - 2026-09-21
### Added
- **`is_qualifying` is documented on the match object.** The field has been served on `GET /matches`, `GET /matches/{matchId}` and `GET /history/matches` for some time and was absent from this reference entirely, which left the one field that separates a qualifying draw from the main draw invisible to anyone reading the docs. Three-valued: `true`/`false` are the source's own assertion, `null` means no source has ever stated it, and `null` is not `false`.

### Changed
- **`round` and `round_code` now state that they are DRAW-RELATIVE.** Both describe the round *within* the draw the match belongs to, and the draw is named by `is_qualifying` — not by the round. A qualifying semi-final carries `round: "... - Semi-finals"` and `round_code: SF`, exactly as a main-draw semi-final does; `Q`/`Q1`..`Q4` appear only where the label itself names the round as qualifying, which most labels do not. `round_code` previously said "this is the field to branch on" without that limit, and two customers independently read a qualifying match as a main-draw one and reported it as a data fault. The data was correct in every case; the documentation was not. No field changed shape or value.

## [1.13.36] - 2026-09-21
### Changed
- **`GET /charting/players` states a sample of 11,803 charted matches, not 11,646.** The charted corpus was refreshed on 2026-09-19 and 184 matches — 133 of them played after 2026-05-24, including the US Open women's draw to the quarter-finals — were loaded into the product on 2026-09-21. `matches_charted` on every response has always been the true per-player denominator and was never affected; the curated-coverage note beside it was quoting an older total and understating the sample. `GET /rally/matches` grew in the same load: 11,822 charted matches and 1,875,132 shot-by-shot points, with the newest women's chart now 2026-09-09. The men's corpus is unchanged because no men's match has been charted since 2026-05-21. No field changed shape.

## [1.13.35] - 2026-09-21
### Added
- **`meta.points.games_short` on `GET /history/matches/{matchId}` counts the completed games the tape holds too few points for.** Raised by a prospect evaluating per-point histories. A game the tape skips whole is a legal `0-0 → 0-0` boundary with the games counter up by one, and the transition test alone cannot see it — so a tape could read `complete: true` with a whole game missing. The measurement now walks the sequence by game boundary and compares what is held for each completed game with the fewest points that game can have contained given the last state it shows (from 0-0 at least 4; from 15-30 at least 5; from 40-40 at least 8; a tiebreak at least 7) — a lower bound, never an estimate. A game the tape skips whole counts; so does a game that ended with no further rows after its last stored point. `> 0` forces `complete` to `false`; nothing is inferred or repaired, and the game's boundary rows are still served exactly as stored. `null` = nothing measured (an empty sequence).
- **`basis_reason` on `GET /matches/{matchId}/points` says why a reconstruction was served instead of the stream.** Present on the `reconstruction` basis only: `stream_absent` (no stored stream rows), `stream_incomplete` (the stream is legal but does not measure complete — it joined mid-match or stopped short — and carries no tags) or `stream_illegal` (at least one transition is not attributable to one point: a gap or a torn row). A stream that is complete, or tagged and legal end to end, is always served on the `live` basis and the key is absent. Additive; nothing else in the response changes shape.

### Changed
- **`meta.points.complete` now means the served sequence holds at least every point the score requires — not merely that consecutive rows are consistent with each other.** True only when the sequence opens at 0-0, every transition is a legal single-point step, it carries at least as many point transitions as the final scoreline implies the match contained, every completed game holds at least as many point transitions as it must have contained (`games_short` is `0`), it reaches a finished final scoreline at love (or the match ended early — retirement/walkover), it is not known-truncated, and no game was withheld (`games_withheld`). `ends_at_final` on the same object now also requires that the last row shows no game in progress — points at love or null, not a tiebreak in progress: a row carrying a finished spine with a game still underway (`[[6,6],[3,4]]` at 15-0) reads `false`, where before the spine alone decided. Some tapes that read `complete: true` until now will read `false`; no row is changed.
- **A recurring score state on the history tape pairs its `serve`/`outcome` by nearest clock, instead of reading null.** Tags on `GET /history/matches/{matchId}` rows are joined from the match's per-point stream by exact score state, and a state the stream asserts more than once (a deuce cycle revisiting deuce) cannot be told apart by the score, so until now it read `null` outright. Where a state recurs the join now pairs by nearest clock within 90 seconds — the tape row's observed clock against the stream point's, each stream point used at most once — and reads `null` otherwise (no candidate within the window, or two at the same distance). Every tag is an observed pairing, state and where needed clock, never an inference from the pattern of play. Reconstructed rows and rows no stream point matches still read `null`.

### Fixed
- **A stored live stream that is complete, or tagged and legal end to end, is served on a completed match; a reconstruction is projected only when the stream falls short.** Until now a measured-complete recorded sequence displaced the stream unconditionally, so a completed match could lose its `serve`/`outcome` tags and every per-point clock the moment a reconstruction landed — a projection carries neither, so a complete tagged stream is strictly more information than any reconstruction of the same match. `GET /matches/{matchId}/points` now keeps the `live` basis whenever the stream is itself measured complete (match-closing point included) or carries tags and is legal end to end (every transition one attributable point, judged in playing order), and serves the projection only when the stream has no rows, is incomplete and untagged, or holds a transition nobody can attribute — `basis_reason` says which. When the reconstruction serves it still serves wholesale; the two sequences are never interleaved. If a completed match reads `reconstruction`, re-read from `after_seq=0` rather than resuming a live cursor into it.
- **A double fault stated on a first serve is a contradiction; the point is served untagged.** A source point whose serve number and outcome contradict each other — a double fault on serve 1 — was carried through as stated. `serve` and `outcome` on such a point now both read `null` on `GET /matches/{matchId}/points` and on the WebSocket frames rather than tagged wrongly; nothing is corrected to a second serve. Stored tags that carried the contradiction have been cleared.
## [1.13.34] - 2026-09-21
### Changed
- **The reference said Davis Cup and the Grand Slams "read null throughout" for the per-point tags; `serve` is in fact stated on the top Davis Cup tiers.** `serve` and `outcome` are stated separately, and the old sentence excluded both on the strength of one of them: team ties and Slams carry no per-point outcome, so `outcome` is genuinely `null` there — but the serve number is stated on them. Measured over completed matches with a per-point stream since 2026-09-12: Davis Cup World Group states `serve` on 22 of 22 matches and World Group I on 41 of 42, while World Group II states it on 0 of 38; `outcome` is null on all of them, on every one of the 14,132 rows. The machine-readable authority was right throughout and is unchanged — a World Group I match answers `enrichment: {"serve": "stated", "outcome": "none"}` and a World Group II match answers `{"serve": "none", "outcome": "none"}` — so this corrects the prose to match what the API already returns, in the direction of more coverage, not less. The `serve` description now names the Davis Cup tiers in its coverage list with the measurement; the `outcome` description now treats the two fields separately instead of excluding a competition from both. No field, endpoint or behaviour change.

## [1.13.33] - 2026-09-21
### Changed
- **`serve` and `outcome` said nothing about qualifying or doubles draws, and the internal reference called both blanket-`null`.** The per-point tags (added 2026-09-12) were documented tour by tour for main draws only. Measured over completed matches carrying a per-point stream since the source went live on 2026-09-12: WTA qualifying states `serve` on 48 of 48, Challenger (men) qualifying on 153 of 155, Challenger (women) on 49 of 51; ITF qualifying states `outcome` (aces and double faults) on 95 of 107 men's and 62 of 74 women's. Qualifying draws are covered like their own main draw, with exactly one real gap — `outcome` on Challenger (men) qualifying, which no source states at all. The doubles half of the old claim is confirmed and now carries its denominator: across 454 completed doubles matches in the same window, not one row carries either field. Both descriptions now state where each field is stated, including the qualifying and doubles positions; `enrichment` per match remains the authority and none of it is a promise about a match not yet played. Found by the every-sweep tag-coverage check, which reads 85 of 86 Challenger qualifying matches carrying `serve` against a documented `null`. No field, endpoint or behaviour change.

## [1.13.32] - 2026-09-21
### Changed
- **A match that ends in a tiebreak closes with the set roll-up row after the decisive tiebreak score.** The match-closing row on `GET /matches/{matchId}/points` was described as if the last point were always a game point one point short of the final, and a match decided in a tiebreak did not fit that shape. The docs now say what the stream actually holds: when a completed match ends in a tiebreak, the stream's last stored row is the decisive tiebreak score itself (7-3, or 8-6) and the closing row is the set roll-up after it — the next game number, `number` 0, `tiebreak` false, `sets` incremented for the tiebreak winner, the set banked 7-6 in `games`, `score` 0-0, `server` null, `winner` the tiebreak winner — the same row the stream stores after every other set-ending tiebreak, so `ends_at_final` reads `true` there. A 10-point match tiebreak still cannot be stated as one point and is refused as before (`ends_at_final: false`), as is a tape that never reached the final.

## [1.13.31] - 2026-09-20
### Added
- **`GET /matches/{matchId}/points` now closes a completed match with the match-closing point, and `ends_at_final` says whether it did.** Raised by a prospect evaluating per-point tapes, who asked where the point that wins the match is. Every row is the state *after* a point, so a game-winning point is carried by the next game's `number: 0` opener — and the match-winning point had no next row to be carried by: the live stream never held it, and a serve statistic built off the stream was missing every match's last point. On a completed match served on the `live` basis the page now ends with one terminal row: `seq` = last + 1, `number` 0, `sets` / `games` the final score, `score` 0-0, `tiebreak` false, `server` null (nobody serves next), `winner` the match winner, `ts` the instant the final score was observed. It is built at read time from the stream's last row and the observed final score, and only when the two are one point apart; nothing is fabricated otherwise. `ends_at_final` (boolean) on the response says whether the sequence served ends on that row: `false` on a completed match whose stream stops short of it (a retirement or walkover, a capture that stopped two or more points short, a closer from deuce or from a match tiebreak that cannot be stated as one point), always `false` on a live match, and on the `reconstruction` basis judged from the projected sequence's last frame. `serve` / `outcome` on the terminal row are null: no source's tag for a match's last point is stored yet. WebSocket and push frames are unchanged.
- **`tagged_at` on every point row, and `?changed_since=` on the same endpoint, so late serve/outcome tags are collectable without a socket.** The same prospect asked how to pick up tags that land after a row was read. `after_seq` is a cursor by `seq`, so it can never return a row already held — and a `serve` / `outcome` tag that lands late lands on exactly such a row; until now the only way to see it was the `point_update` frame on a WebSocket. Every row now carries `tagged_at`, the UTC instant its tags landed (null while none has, and on every `reconstruction`-basis frame), and `?changed_since=<ISO-8601 instant>` (`2026-09-20T00:35:18Z`; `Z` or an offset, a naive value is read as UTC, a date alone is refused) returns only the rows whose `ts` **or** `tagged_at` is later than that instant, in `seq` order, paged as usual and composable with `after_seq`. The post-match recipe: read the match, keep the instant, re-read with `changed_since=<that instant>` and replace held rows by `seq`. Anything that is not an ISO-8601 timestamp is a `400 bad_changed_since`. On the `reconstruction` basis no row carries a clock or a tag, so a `changed_since` read of it is an empty page: that sequence is final at first read.

## [1.13.30] - 2026-09-20
### Changed
- **The ATP per-point outcome row said "full" as a projection, not a measurement.** In the 30 days since ATP per-point outcomes went live (2026-09-12), no ATP main-tour event was actually played — the only tour tennis in that window was a Grand Slam and Davis Cup, neither of which carries per-point outcomes — so every ATP main-tour match carried no outcome tags at all, while the docs asserted `full` (ace, double fault, winner, forced error, unforced error) unconditionally. The row now names the tours covered (ATP 250 / 500 / 1000), states plainly that Grand Slams and Davis Cup are not on it and read null throughout (check `enrichment` per match), and gives the first date the claim was actually measured against a played tour event: the week of 2026-09-22.

## [1.13.29] - 2026-09-20
### Changed
- **The `GET /history/matches` listing's point-completeness ledger now judges the same raw sequence the per-match read serves, re-sent rows dropped — not the `clean` collapse.** The ledger's previous default basis, `clean`, collapses the tape to one row per distinct score state; that collapse can delete a real deuce point — two rows sitting at 40-40 with no advantage row between them is a legitimate rally, not a duplicate — and call the resulting, shorter tape point-complete when the tape actually served is not. The ledger now judges the raw sequence with provable re-sends dropped, the exact judgement the per-match read makes and publishes as `meta.points.complete`, so `tape.points_complete_default` on the listing and `meta.points.complete` on a fetched match agree by construction instead of disagreeing on a sequence the read never served. Measured on 7,717 completed matches scored since 1 Sep: the `clean` collapse called 70 of them point-complete whose served (raw) tape was not, and missed 810 whose served tape was. `clean` remains available only as a request option (`?sequence=clean`); rows scored before 2026-09-20 keep `points_basis: clean` until the nightly re-score reaches them. `tape.points_basis`, `tape.points_complete_default` and `tape.points_complete` descriptions updated to match.
### Fixed
- **`tape.computed_at` on the `GET /history/matches` listing carried the serving host's UTC offset (`+03:00` on prod) instead of a trailing `Z`.** Same instant, valid ISO-8601, but every other timestamp in the payload — `meta.generated_at`, each row's `timestamp` — ends in `Z`, so a consumer diffing `computed_at` against either had to normalise it by hand first. Now projected to UTC with a trailing `Z` like the rest of the surface.

## [1.13.28] - 2026-09-20
### Added
- **`meta.points.games_withheld` on `GET /history/matches/{matchId}`.** Present whenever reconstructed rows are in the response: the count of games whose recorded points were internally inconsistent — a recorded score state that repeats or moves backwards partway through the game — and whose in-game points are therefore withheld rather than published. The game's opening `0-0` row is still served, so the games spine stays intact; nothing is repaired, reordered or inferred — a game is served exactly as recorded, or not at all. `> 0` forces `meta.points.complete` to `false`. `null` means not measured: either the reconstruction predates this check, or it was built by merging more than one point record rather than from a single one.
- **`tape.points_complete_default`, `tape.points_complete_recon` and `tape.points_basis` on the `GET /history/matches` listing.** `points_complete` on that listing is a best-basis OR: the ledger's default basis is the `clean` collapse of an observed tape, while the per-match read serves and measures the `raw` sequence, so `points_complete: true` can sit next to `meta.points.complete: false` on the same match with both honest about their own sequence. These three fields say which measurement produced the `true` and on which sequence — `points_complete_recon: true` means "fetch it with `?points=complete`". All null when not yet measured.
- **`meta.points.resent_rows` on `GET /history/matches/{matchId}`.** A row identical to the row before it is the same state re-sent by a source on its timer, which the raw tape carries by design — no point separates the two rows, so they no longer count as a non-point transition. `transitions_total` is now `rows − 1 − resent_rows`. `resent_rows` is `0` on a `clean` or `recon` basis: the collapse already removes re-sends, and in a reconstruction one row is one point, so a repeat there is a tear in the recorded sequence and is never dropped.
### Fixed
- **A finished-match point record that moved backwards inside a game was being reconstructed as if it were legal.** Since July 2026 some recorded point sequences have not been monotone within a game (a real example: 40-30, 15-15, 15-30, 30-30, 15-30, 30-30, 30-30, 40-30 — 547 of 586 August ATP/WTA matches carried at least one such game). The tape builder kept the longest forward-moving chain through the inconsistency and published the result as an ordinary reconstructed row, so a state like 30-30 repeating three times in a row was served as fact. Those games are now withheld whole instead — counted in the new `games_withheld` field — rather than fitted into a plausible-looking sequence.

## [1.13.27] - 2026-09-20
### Added
- **`GET /history/matches/{matchId}` tape rows now carry `origin`, and observed rows carry `serve` / `outcome`.** Raised by a prospect evaluating reconstructed tapes as evidence for an independent model, who asked how to tell observed from reconstructed rows explicitly, when a reconstruction landed, and whether the per-point serve/outcome tags reach the history tape at all. `origin` (`observed` | `reconstructed`) is read from the row's stored provenance — the same fact that nulls the clock on a reconstructed row, never the null clock itself — so a caller no longer has to treat `timestamp: null` as an inferred marker. `serve` (`1` | `2` | null) and `outcome` (`ace` | `double_fault` | `winner` | `forced_error` | `unforced_error` | null) are joined onto **observed rows only** from the per-point stream by EXACT score state: set count, every set's games, in-game points and the tiebreak flag all equal. A tape row stores no point ordinal, so a score state the stream asserts more than once (a deuce cycle revisiting deuce) is ambiguous and reads null, as does a row no stream point matches and every `reconstructed` row — nothing is inferred from the score. All additive on `GET /history/matches/{matchId}`; the pre-2023 `ArchiveTape` (every row reconstructed) does not carry `origin`, `serve` or `outcome`.
- **`meta.reconstructed_at`, `meta.observed_span` and `meta.enrichment`** on the same endpoint. `reconstructed_at` is the write time (UTC) of the newest reconstructed row actually served, null when none is; `observed_span` is `{"first", "last"}` — the `timestamp` of the first and last observed rows served, in served order, null when none is; `enrichment` is `{"serve": "stated" | "none", "outcome": "full" | "ace_double_fault" | "none"}`, the vocabulary that actually landed on this response's rows (`none`/`none` on a wholly reconstructed tape). All three are measured on the rows returned, after any `sequence=clean` collapse.
### Changed
- **`meta.points.available_complete` is now read-through instead of nightly-only.** It still answers from the nightly ledger when the ledger has an entry. When the ledger has none yet — a reconstruction that landed after the last nightly run — and this read served a reconstruction, it now answers from the live verdict just measured on that reconstruction instead of `null`. It reads `null` only when there is no ledger entry and nothing was reconstructed on this read to measure. No field or endpoint added; behaviour change on an existing field.

## [1.13.26] - 2026-09-20
### Fixed
- **Team-competition matches now carry the surface of their tie.** Davis Cup, Billie Jean King Cup and Laver Cup matches published `surface: null` on the match and on `tournament.surface` — 268 of 268 team-event matches in the 60 days to 2026-09-20. 1.13.25 documented that null as structural; it was only structural for the data we held. Every surface we held was per tournament, and a team "tournament" (`ATP Davis Cup - World Group I`) is a tier with a draw stage, not a surface; a tie is played on whatever its host nation chose. Each tie's published record states the surface, venue and indoor/outdoor flag, so the API now holds one row per tie and resolves each match to its tie by competition, date window and the nations on court — answering only when a single tie remains, never from a nation, a name or a previous tie. Existing team-event matches (last 60 days and upcoming) were backfilled with one audit row per write; new ties are picked up as they are drawn. Ties whose venue the ITF has not announced stay null. `tournament.surface` for a team competition remains null by design: the surface belongs to the tie, and it is published on the match. Raised by a public report that Davis Cup match 191867 returned `surface: null`; that match now serves `hard`. Payload shape unchanged.
### Changed
- **`Match.surface` and `Tournament.surface` descriptions** now state the per-tie rule for team competitions instead of describing the null as permanent.

## [1.13.25] - 2026-09-20
### Fixed
- **A match that had been given a `tournament_id` was never given the surface that id serves.** `matches.tournament_key` was backfilled on 2026-09-04 for matches that had been publishing `tournament_id: null`; the pass gave those rows an id and stopped there. The tournament-surface fallback runs only in the ingest upsert, and every repaired row was already terminal, so it never ran again: 2,533 matches (2026-06-21..2026-09-04, all ITF) published `surface: null` while `GET /tournaments/{id}` — for the id that same row hands you — answered `"surface": "hard"`. Two surfaces for one question, each written by a different writer. Measured and wire-confirmed before the repair on match `186637` (`surface: null`, `tournament_id: "12158"`) against `/tournaments/12158` (`"surface": "hard"`), and after it on the same row. All 2,533 now carry the surface their own tournament states; `indoor` was filled from the same tournament row where the match held none. Nothing after 2026-09-04 was affected — the same commit's ingest hook sets the key before the fallback reads it, so the forward path has been correct throughout and the weekly count is flat zero since. The repair resolves surface through the same chain the ingest uses (tournament-name map first, tournament row second), so a later upsert cannot answer one of these rows differently. Match-level `surface` null over the previous 90 days: 19.8% before, 11.8% after. No field or endpoint added.
### Changed
- **`Match.surface` and `Tournament.surface` now say when they are null and why.** Both were documented as nullable with no account of the population, while the `tournament_id` field beside them carries a measured one. The remaining match-level nulls are two structural groups and an 8-row residue: UTR events, which are not in our tournament list at all (and so publish `tournament_id: null` too), and TEAM COMPETITIONS — Davis Cup, Billie Jean King Cup, Laver Cup — where the surface is the host nation's choice per tie, so neither the season-long tournament row nor the match has one to state. Raised by a public report that Davis Cup matches return `surface: null`. For those 35 tournament rows a value outside hard/clay/grass is rejected rather than published. No behaviour change.

## [1.13.24] - 2026-09-20
### Changed
- `GET /matches/{matchId}/score` no longer answers 404 for a settled match whose live-score rows were retired by the 90-day retention sweep, or that only ever had an archived final. When there is no live row at all, a match with a non-null `outcome` (completed, retired, walkover, default, abandoned, unresolved) is answered from its archived final — the same read `GET /matches?status=completed` already embeds, through the same serializer — so the listing and the single-match read can no longer disagree about whether a score exists. Unchanged: a live match always reads its live tape (the archive never outranks it); an upcoming match with no row, a cancelled match that was never played, and a settled match with nothing recorded anywhere still answer 404. An archived final carries `age_seconds`, `observed_age_seconds`, `sources_count` and `accepted_at` as null — no clock is claimed for a state nobody watched — and `timestamp` null where the archived row has none; the Score object still carries no data-source label, `GET /history/matches/{matchId}` `meta.point_source` says whether the final was observed or reconstructed. Behaviour change on the API side 2026-09-20; measured at the change: 13,437 completed matches from the previous 180 days, 157,170 all time, now answer `/score` instead of 404. No field or endpoint added.

## [1.13.23] - 2026-09-20
### Fixed
- **`GET /rankings` accepted `?surface=`, `?min_matches=`, `?activity_weeks=` and a contradicting `?tour=` on the official systems, and silently ignored all four.** Measured on production before the fix: `?system=atp&surface=clay`, `?system=atp&min_matches=200`, `?system=atp&activity_weeks=4` and `?system=atp&tour=wta` each returned `200` and the plain overall ATP table, byte-identical to the same call with no parameter at all; `?system=atp&tour=zzz` was accepted too. All four are documented "Elo only" / "Elo listing" and are read nowhere else, so a caller asking for a clay ATP leaderboard received the overall one with nothing in the response to say the filter had not run. The `elo` branch was correct throughout and is the control that makes this a defect rather than an empty population - `?system=elo&tour=atp&surface=clay` returns a genuinely different top 10 from `surface=hard`, and `surface=zzz` is refused with the valid list. Unlike the `has_market` hole fixed in 1.13.21, this one cannot be closed by making the filter act: there is no clay ATP ranking and no WTA row in an ATP table. `surface`, `min_matches` and `activity_weeks` are now a `400` when no requested system is `elo` (a mixed `?system=atp&system=elo&surface=clay` still passes); `tour` is a `400` only when it contradicts a system the caller NAMED, or when that system is not an ATP/WTA walk. `?system=atp&tour=atp` is redundant rather than wrong and still answers, and the implicit default system set is unchanged.

## [1.13.22] - 2026-09-20
### Added
- **`GET /history/archive/players` now takes `?id=` (alias `?player_id=`), so the corpus person id we publish can finally be looked up.** Archive match rows have published that id as `winner.player_id` / `loser.player_id` since 2026-08-03, and this endpoint has published it as `id` and described it in those words — but the only surface accepting the value was `/rankings?archive_player=` — ULTRA, `system=elo` only, and it answers with RATINGS, not the person. So the PERSON could not be reached by id at all: a reader holding a corpus id could only go back to the NAME. It is a filter on the list rather than a `/history/archive/players/{id}` detail route on purpose: the natural key is `(tour, source_pid)`, the two tours number independently, and 14,627 corpus person ids are live in BOTH (measured 2026-09-20) — a detail route would have to pick a tour and would return the wrong human for those ids without saying so. The list returns every person wearing the id; add `tour` to narrow it to exactly one. Sending `id` and `player_id` with different values is a `400`.
### Fixed
- **A corpus person id sent to `GET /players/{playerId}` returned a bare `404` that explained nothing.** The roster (`/players`, ids 1-37033) and the results-archive person registry (100001-270580) are separate, deliberately disjoint id spaces - 0 of 137,483 corpus ids resolve on `/players/{playerId}` - and the only id-shaped route with `player` in its name was the roster one. The `404` now carries `detail` and a `see` pointer at `/history/archive/players?id=...` when the id resolves in the archive registry; an id from neither space keeps the plain body. The same signpost is on `/players/{playerId}/stoppages` and `/players/{playerId}/injuries`. The status is deliberately still `404` and not `410`: `410` asserts the id once existed HERE, and it never did. The person is never named in the `404` - the archive is History-gated and `/players/{playerId}` is not.
- **`GET /players/{playerId}` was missing its `410` in this specification.** The route has answered `410 PlayerMerged` with a forwarding address for a merged or retired player id for as long as its two stoppage aliases have, and both aliases documented it while the main detail endpoint did not. Now documented, along with a `PlayerNotFound` schema that states exactly when `detail` and `see` are present.

## [1.13.21] - 2026-09-20
### Fixed
- **`GET /matches` accepted `?has_market=` and silently ignored it, and `status=cancelled` ignored `?has_analysis=` as well.** The filter was implemented in the shared query builder on 2026-09-15 and exposed on `/history/matches` the same day, but it was never wired to `/matches`: every row published `has_market`, the query string was accepted, and the unfiltered page came back under a `200`. Measured on production before the fix — `status=live` returned the same 14 rows (2 with a market) for `has_market=true`, `has_market=false` and no filter at all; `status=completed` the same 100 rows (38 with a market); `/history/matches` was correct throughout (40/40 and 0/40). Five of the eight status x filter combinations returned a wrong answer under a success code. Both filters now apply on every status, and an unparseable value is a `400 bad_has_market` / `bad_has_analysis` as documented.
### Added
- `has_analysis` and `has_market` are now DOCUMENTED as query parameters on `GET /matches`. `has_analysis` has worked on `live`, `upcoming` and `completed` since 2026-09-14 and `has_market` works everywhere from today, but neither appeared in this specification, so the only filter a reader could find was `has_market` on `/history/matches`. The prose telling callers to "filter the slate first" was therefore advice with no documented instrument behind it.

## [1.13.20] - 2026-09-19
### Fixed
- **The two win-probability regime boundaries published in 1.13.19 were three hours late, and are corrected here: 2026-08-18T08:29:28Z and 2026-09-16T07:59:54Z.** Both switch instants were read off `config.updated_at`, a column this application stores in **naive local wall time (UTC+3)**, and were published as if they were UTC. Verified six independent ways on 2026-09-19: six config rows whose own value is an epoch each read exactly +3 h against their `updated_at` (e.g. `monitoring.worker_heartbeat_ts` = 2026-09-19T20:22:46.465Z stored as `23:22:46.467`). The corrected instants are the config switches themselves — `win_probability.match_tiebreak_detection_enabled` at 2026-08-18 08:29:28.93Z and `win_probability.itf_pricing_draw_rule_enabled` at 2026-09-16 07:59:54.76Z — which is the earliest instant from which a state can carry the new rule, and therefore the safe place to cut.
- With it, the measured lag of the version string: the `+itfdraw-2026-09-16` suffix first appears on rows generated 2026-09-17T05:04:25Z, which is **21 h 04 m** after the rule landed, not 18 h 02 m. That figure had been derived from the same three-hour-late instant. `2026-09-17T05:04:25Z` and `2026-09-12T12:08:17Z` were both taken from `win_probability_meta.generated_at`, a timezone-aware column, and are unchanged and correct.
- Anyone who segregated a corpus on 2026-08-18T11:29:28Z or 2026-09-16T11:02:00Z should re-cut: the three hours before each corrected instant are on the wrong side of the split.

## [1.13.19] - 2026-09-19
### Changed
- `Score.win_probability_meta`: the two win-probability **regime boundaries** are published here for the first time, so a customer can segregate a recorded corpus without asking us. Two changes moved published live probabilities before `model_version` reflected them — 2026-08-18T11:29:28Z, when the over-inclusive deciding-set rule for lower-tier singles began, and 2026-09-16T11:02:00Z, when the draw-based rule replaced it (BOTH INSTANTS WERE THREE HOURS LATE AND ARE CORRECTED IN 1.13.20 — use 08:29:28Z and 07:59:54Z) (up to 0.20 on affected deciding-set states) — so the cut is on `generated_at`/`timestamp`, never on the version string. Published in the application's internal reference on 2026-09-17 and not ported here until now; docs.livetennisapi.com, which is the artifact a customer opens, carried none of it.
- The same description states, newly measured, that `model_version` is **not** a safe discriminator across the second boundary: the `+itfdraw-2026-09-16` suffix first appears on rows generated 2026-09-17T05:04:25Z, 18 h 02 m after the rule landed (corrected to 21 h 04 m in 1.13.20). Measured against production on 2026-09-19: in that gap 33,510 states across 351 matches — 9,719 states over 113 matches at the ITF M15/W15/W35 levels the rule governs — were computed under the corrected rule while still carrying `markov-population-2026-08-23`. A cut on a whole-day boundary mislabels exactly those rows; a cut at the 11:02:00Z instant does not. The previous internal wording ("timestamp only up to 2026-09-17") was right to the day and vague by eighteen hours.
- `Score.win_probability_meta.model_version` now carries a description of its own, and the pre-stamp caveat is stated with its instant: no row generated before 2026-09-12T12:08:17Z carries `model_version` or `generated_at` at all.
- `HistoryTapeRow.win_probability_p1`: documented that the tape carries no model-regime stamp — no `model_version` or `generated_at` column here or in the bulk `tape` packages — so a recorded tape corpus is segregated by the row's own `timestamp` against those two instants.

Documentation only. No field, endpoint or wire value changed.

## [1.13.18] - 2026-09-19
### Fixed
- `LivePoint.number` (`GET /matches/{matchId}/points`, the `point` frame, the webhook `point` event): the field is documented as **null when we joined the game already in progress**, and the API now writes null there instead of `0`. `0` asserts a game's opening state, and on a game we picked up mid-way that is false — how many points it already holds is not derivable from the score, because the deuce zone maps many ordinals onto one score, and it is never guessed. Measured on 2026-09-19, 1,341 rows over three days carried `number: 0` at a non-love score. A second defect in the same computation is fixed with it: a late-arriving row for a *different* game committed between two points of the game in progress reset the ordinal, so on match 191801 `seq` 65 and 67 were both `(set 2, game 1, number 0)` — at 15-15 and 15-40 — with `seq` 66, a point of set 1 game 9, between them. The ordinal now continues within its own game regardless of what arrived in between. The schema already permitted null; only the description and the written values change.
### Changed
- Documented, in all three places the replay guidance appears, that `(set, game, number)` **orders** points and does not **identify** them: the tuple may repeat, and `number` may be null. A repeat on the live basis is a re-statement of a game by a second source, not a correction — there is no revision id, superseded-`seq`, version or correction flag, because rows are append-only and never rewritten. `after_seq` therefore never needs a full refetch, and the page-level `quality` field already reads `revised` when a page contains such a re-statement. `seq` remains the only unique, stable per-row key.

## [1.13.17] - 2026-09-18
### Added
- Native WebSocket **close codes**, documented for the first time. Every refusal sends its `error` frame and then closes with a code that says what to do next — `1013` Try Again Later for transient refusals (`connection_limit:per_key`, `connection_limit:server`, `service_unavailable`), `1008` Policy Violation for anything a retry cannot fix (`unauthorized`, `upgrade_required`, `email_unverified`, `client_blocked`, `bad_json`, `no_topics`, and any mid-stream loss of access), `1012` on a restart, `1000` on a normal close. The close reason repeats the frame's `error` string, so `(code, reason)` is a complete diagnosis even if the frame was missed. Behaviour change the same day: refusals raised during the *handshake* previously closed `1000` with an empty reason, indistinguishable from an orderly shutdown, so a client awaiting its `subscribed` ack saw only a normal close. The error frame was, and still is, delivered before the close; only the close code and reason changed.
### Changed
- `GET /matches/{matchId}/points`, the `point` frame and the `points` signal: **`seq` is arrival order, not match order, on the live basis.** It is assigned in commit order, and points of a live match arrive by more than one path at different speeds, so a point from a set that has just ended can be committed after points from the set that follows it and carry the higher `seq`. Each row is self-consistent; reading the tape in `seq` order can show the set or game counter step backwards. Measured over a recent seven-day window this affected a minority of live matches, and never the `reconstruction` basis. `seq` remains the right key for paging, dedup and resume, and is the wrong key for chronology — sort by `(set, game, number)` to replay in playing order. The spec previously said "ordered per match by `seq`", which reads as chronological. Documentation only; nothing on the wire changed.

## [1.13.16] - 2026-09-18
### Changed
- `GET /usage` → `today.remaining_day`: documented as the day allowance less **SERVED** calls (`calls - errors`), and the API now computes it that way. Refused requests have never spent the daily allowance — the `429` guidance in this spec already said so — but the endpoint subtracted gross calls, so it under-reported what a key could still send by exactly its error count. Measured on 2026-09-18, one ULTRA key was shown 14,360 fewer requests remaining than the API would have served it. `today.calls` and `today.errors` are unchanged: raw counters of everything the key sent.

## [1.13.15] - 2026-09-18
### Fixed
- `event_status` (match object): the enum omitted **`Finished`** and **`Unresolved`**. `Finished` is the value the field carries on a normally-completed match and is by far its most common — 144,266 of the 150,678 rows carrying one, measured on 2026-09-18 — so a client generated from this spec with strict enum validation rejected the majority of completed matches. Both values are listed now. The API has always published them; only the spec was wrong, so nothing on the wire changed.
### Changed
- `event_status` description: "NULL means the match completed normally" was wrong in the direction that matters — null means nothing was ever stated for the match, which covers matches that ran their course and matches nothing was ever said about alike. Branch on `outcome`, not on the absence of a badge.
- `event_status` description: `event_status: Finished` while `status` is still `live` is documented as the pending-final state (one source has called the match over, the final is not confirmed). The score stands still through it — `stale` true, `age_seconds` climbing. Measured over the seven days to 2026-09-18, across 649 matches, that gap closed in 111 s at the median and 911 s at the ninetieth percentile; 85 ran past ten minutes.

## [1.13.14] - 2026-09-17
### Changed
- Plan end: when a paid plan's period ends (or a renewal goes unpaid) the same key now drops to the FREE tier automatically instead of being switched off — nothing is re-issued, free endpoints keep answering at the free limits, paid endpoints answer `403 upgrade_required` from that moment, and subscribing again lifts the same key. Behaviour change on the billing side effective 2026-09-17 19:59 UTC; keys of plans that ended in the previous 30 days were moved to FREE the same evening. No field or endpoint changed.

## [1.13.13] - 2026-09-17
### Changed
- `GET /history/matches/{matchId}` `tiebreaks` / `meta.tiebreaks_source`: the timing was stated wrongly. The `summary` and `reconstruction` kinds were described as "recorded at completion"; they are written by a finals pass that runs once a day, so a match that finished earlier the same day commonly reads null for its 7-6 sets and carries them from the next pass onward. Only the `tape` kind is available the instant a match ends. Measured 2026-09-17: 72-100% of 7-6 sets populated on matches completed over the five previous days, 8% on matches completed the same day. Documentation only — no behaviour or field changed.

## [1.13.12] - 2026-09-16
### Changed
- `GET /history/matches/{matchId}` `tiebreaks`: per-set breaker finals are now filled from the point-by-point reconstruction and from the sources' set summaries when the live tape stopped one point short (measured before this change: null on about 99% of 7-6 sets — 297 measured, 3 populated). New `meta.tiebreaks_source` says, per set, whether the final came from `tape`, `summary` or `reconstruction`. The response shape is unchanged.

## [1.13.11] - 2026-09-16
### Added
- `GET /players/{playerId}/stoppages` (PRO) and its alias `GET /players/{playerId}/injuries`: one player's in-match stoppages (medical timeouts, trainer calls; toilet breaks, pauses and other stoppages on request) plus the matches the player retired from or gave a walkover, newest first, over a window that defaults to the last 180 days. `meta.latest_medical_timeout` / `previous_medical_timeout` answer "the latest and the one before"; `meta.record_starts` states where each record begins (stoppage events from 2026-09-12; outcomes from 2026-08-18). In-match stoppages and match outcomes only; there is no off-court injury record.

## [1.13.10] - 2026-09-15
### Changed
- `Score.sequence`: a backwards move on `GET /matches/{matchId}/score` has two documented causes, not one — a withdrawn state, or the read deferring to a strictly higher-trust source's fresh state (about 1% of live reads). On the push feed and the native WebSocket the sequence only ever rises.

## [1.13.9] - 2026-09-15
### Added
- `Score.accepted_at` (string|null, live score reads and push frames): the instant we accepted this state, stamped once and never refreshed — the clock to difference a latency study against.
### Changed
- `Score.timestamp` documented for what it is: our clock, stamped at acceptance and then refreshed (at most every 8 s) while the owning source keeps re-asserting an unchanged state, so on a live read it is usually the last-assertion instant. It was described as "when this state was true"; it never was. Never an observation time from outside our process.
- The `Score` schema on this site now carries the full field set and descriptions: `sequence`, `age_seconds`, `stale`, `observed_age_seconds`, `sources_count` and `detail` were missing from the published table, and `sets`/`server`/`is_tiebreak`/`win_probability_p1`/`danger`/`timestamp` had no description.

## [1.13.8] - 2026-09-15
### Changed
- Wording correction to 1.13.7: the pre-match hold rates enter the engine **snapped to a 0.01 grid**, not "rounded to three decimals". The mechanism and every field are unchanged; only the stated granularity was wrong.

## [1.13.7] - 2026-09-15
### Changed
- `win_probability_meta.market_anchored` is documented for what it always was: the market-prior anchor **applies to this match** (a two-sided pre-match price and a pre-play first score). It was described as "whether the anchor moved `win_probability_p1`", which is a per-row claim the flag never made — a small anchor shift can solve to a probability identical to `win_probability_p1_model`. Recorded values keep their meaning.
### Added
- `win_probability_meta.anchor_effective` (boolean|null): this row's `win_probability_p1` differs from `win_probability_p1_model`. The per-row test `win_probability_p1 != win_probability_p1_model` works on frames recorded before this field existed.

## [1.13.6] - 2026-09-15

### Added
- `GET /history/matches/{id}/prices` (PRO): the per-point price history — one row per played point with the
  score state the BASIC tape publishes and, per neutral side, the match-winner quote in force when the point was
  captured (`bid`, `ask`, `mid`, `spread`), with `lag_seconds` and an honest `resolution` label (`tick`, `minute`,
  `coarse`). Works on a live match too; 404 `no_market` when no market is mapped.
- `GET /history/matches?has_market=true|false` and a `has_market` flag on every history row, so a match with a
  price tape can be enumerated before it is pulled.

### Changed
- Price retention: from 2026-09-15 the in-play ticks of a match with a mapped market are kept at full resolution
  and are not deleted; pre-match and idle ticks keep the existing tiers. Earlier ticks were already thinned.
- `GET /matches/{id}/prices` answers 404 `no_market` for a known match without a market (it said `not_found`).

## [1.13.5] - 2026-09-14

### Changed
- `pbp_coverage: "point"` now means a per-point stream has **delivered** for the match — at least one
  played point past the `seq` 1 opener. Until then it reads `"game"`, including for a listed match whose
  stream holds only its opener because play has not started. Previously any point row, including the
  opener written before the first ball, was enough for `"point"`, so a client told to gate on the field could
  subscribe to a match that never advanced. The admission gate we recommend is `sequence > 1` together with
  `stale: false`. On the server, a match flagged live whose entire tape is still opener rows is demoted back to
  upcoming after twenty minutes, so such matches no longer linger in the live list.

## [1.13.4] - 2026-09-14

### Added
- ITF World Tennis Tour **qualifying rounds** (singles) are now listed and live-scored:
  matches appear in `GET /matches` with `round`, `tournament` and `scheduled_time`, receive
  live scores while in play and complete on the official result. Sundays and Mondays, the qualifying days,
  were previously almost empty because the published schedule carries main draws only. `GET /fixtures` still
  follows that schedule and does not list qualifying.

## [1.13.3] - 2026-09-13

### Changed
- WTA / WTA 125 stoppages now arrive in two layers. The match state is read within
  about 20 seconds and yields `trainer_called`, `toilet_break_*` and `stoppage_*` rows (player
  null). A later event layer with a variable delay — measured on
  2026-09-13 from about one minute to an hour behind play — adds `medical_timeout_start/end` with the player and the exact instants. The
  1.13.1 note implied the event layer was live; it is not.

## [1.13.2] - 2026-09-13

### Added
- ATP main-tour stoppages: the live match stage is now watched for its
  medical-timeout and interruption stages. Those stages exist in the vocabulary but have not yet
  been observed on a tennis match, so ATP rows are documented as mapped, not yet proven; they
  carry `player: null` and an `at` equal to the instant the stage was observed.

### Changed
- ITF coverage note: the first medical timeout was observed and published on 2026-09-13.

## [1.13.1] - 2026-09-13

### Added
- Scorer-stated stoppages for **WTA and WTA 125** singles: `medical_timeout_*`, `trainer_called*`,
  `toilet_break_*` and `stoppage_*` rows are now published for those tours
  (measured over 138 finished matches: 27 physio calls, 65 treatment records, 22 suspensions).
  Same fields, same endpoints, same WebSocket signal. `stoppage_start.reason` gains `heat`,
  `darkness` and `injury`; every `stoppage_end` carries `reason: "resumed"`.

- Scorer-stated stoppages for **ITF World Tennis Tour** singles from the court's live-scoring
  state: `toilet_break_*`, `medical_timeout_*`, `trainer_called*` and `stoppage_*` rows on entering
  and leaving the state, with `duration_seconds`; `player` is null on these rows because the
  live-scoring state names the state, not the player.

### Changed
- Coverage note: WTA, WTA 125, Challenger, UTR and ITF singles are covered; ATP main tour is not
  covered yet and is stated as not covered.

## [1.13.0] - 2026-09-13

### Added
- `GET /events` (PRO): the **slate-wide events feed** — the rows of `GET /matches/{id}/events`
  for every match in one call, oldest first, cursor by `after_id` (`meta.next_cursor`, null =
  caught up), `since` as the first-call UTC lower bound, `type` as a comma-separated list of
  event types or the family name `stoppages`. Rows carry `id` and `match_id`. One request per
  tick covers the whole live slate: medical timeouts across every live match on PRO by polling.
- `SlateEvent` schema; `Event.type` documents the full vocabulary.

### Changed
- Stoppage coverage, corrected: scorer-stated `medical_timeout_*`, `trainer_called*` and
  `toilet_break_*` rows exist for **Challenger and UTR singles**. The 1.11.0/1.12.0 text said
  ATP, WTA and WTA 125 as well; measured over 11 days those tours' scorer data carries none
  (0 of 70 finished matches each, against 22 of 70 for Challenger). Main-tour and ITF medical
  timeouts are not covered yet; the note changes the day they are live.

## [1.12.0] - 2026-09-12

### Added
- **`serve` and `outcome` on live point rows** (`GET /matches/{matchId}/points`, the
  `point` frames): the serve the point was played on (1 | 2) and how it ended
  (`ace` | `double_fault` | `winner` | `forced_error` | `unforced_error`), as
  stated for the point, joined onto our rows by exact state; `null` when not
  stated. Coverage per match in the new `enrichment` object; per tour in the reference.
- **`point_update` frame** on the point opt-in — a point's `serve`/`outcome` landing
  after its `point` frame; apply by `seq`.
  Asked by an ULTRA customer trading on serve outcome.
- **`published_at`** on every data frame of the native WebSocket and the push feed:
  the UTC instant (ms) the frame left our process — the third clock next to the
  state's `timestamp` and a point's `ts`, so processing and transport latency can be
  separated. Asked by a prospect running a latency benchmark.

## [1.11.0] - 2026-09-12

### Added
- **Medical timeouts, trainer calls and toilet breaks as events** on
  `GET /matches/{matchId}/events`: `medical_timeout_start/end`, `trainer_called/_end`,
  `toilet_break_start/end`, each with `player` (the player concerned), `at` (UTC),
  the `score` at that instant, `reason` and `duration_seconds` on the end row — as
  the match scorer states them (ATP, WTA, Challenger, WTA 125, UTR singles).
  `stoppage_start/end` now carry a stated `reason` (`weather` | `other`) when one
  exists. Asked by a prospect building on medical timeouts.
- **`pause_start` / `pause_end`** (`basis: inferred`): interruptions of play measured
  from our own point clocks, on every live match, never labelled medical.
- **`signals:["stoppages"]`** on the native WebSocket and the stoppage family on the
  `signal:*` push channels — every row above pushed the moment it is recorded.

## [1.10.1] - 2026-09-12

### Clarified
- A ranking tie is two rows with the same `rank` (doubles partners always tie).

## [1.10.0] - 2026-09-12

### Added
- **`win_probability_p1_model`** and **`win_probability_meta`** on ULTRA live score
  objects: the same model read computed without the market-prior anchor (a
  probability no market price touched), plus `model_version`, `generated_at` and
  `market_anchored` for the pair. `win_probability_p1` is unchanged. Asked by an
  ULTRA customer who needed to know whether the live probability is independent of
  market prices — on anchored matches it is not, and now the row says so.
- **`basis`** on status-ledger rows (`observed` | `backfill`); the ledger now reaches
  back to the per-match stamps held before it existed (completions from 2026-08-21,
  promotions to live from 2026-09-05), one reconstructed row per stamp, labelled.

- **`system=atp_doubles` / `system=wta_doubles`** on `/rankings`: the official
  weekly doubles tables (individual players), in both modes at the same gates as
  `atp`/`wta`, never included implicitly. Loaded from 2023 forward.

### Clarified
- Status-ledger rows are ordered by their instant (`at`), not insertion order.

## [1.9.9] - 2026-09-12

### Clarified
- The status ledger records from **2026-09-11T22:45:48Z** (its first row), not the
  calendar date of the deploy. Reported by an ULTRA customer reading match 188711.

## [1.9.8] - 2026-09-12

### Added
- **`GET /matches/{matchId}/status-history`** — the per-match status ledger:
  every `status` / `event_status` transition with the UTC instant we published
  it, the value before and after, the derived `outcome` and the score at that
  instant. Append-only, oldest first; rows exist from 2026-09-12. History
  capability (BASIC and the Historical Data plans). Asked for by a researcher
  reconciling corrections against the moment they were published.
- **`stoppage_start` / `stoppage_end` events** on `GET /matches/{matchId}/events`:
  an in-play suspension with the score at the moment, `reason` (`unknown` until a
  source states one — never inferred) and `duration_seconds` on the end row. Asked
  for by a product builder wanting medical timeouts as an event.

## [1.9.7] - 2026-09-10

### Added
- **`Match.outcome`** is now documented on the Match schema (it has been on
  every match since 2026-08-18): `completed | retired | walkover | default |
  abandoned | unresolved | null`, derived from `status` + `event_status`.
- **`outcome: unresolved`** — a match every source lost before a result is
  closed unfinished and says so: `score` is the last state observed, `winner`
  is null, no result is asserted; it flips to `completed` with the proven
  final when an authority confirms the result. Until 2026-09-10 such closes
  were published as `completed` with a mid-match score, which an ULTRA
  customer read as a wrong result.

## [1.9.6] - 2026-09-10

### Added
- **`stats.ratings_as_of`** on `GET /players/{id}` — the date (UTC) the `ratings`
  block was last refreshed. The current Elo is now refreshed every week for every
  rated player from the published rating tables (Tuesdays); before this the rating
  carried no date and a May capture read as this week's. Reported by a PRO customer
  building pre-match research.
- **`GET /history/packages/{period}?format=corrections`** — a CSV keyed by
  `match_id` (`match_id, field, before, after, tournament_key, source,
  corrected_at`) on every package whose stored data was repaired after publication,
  listed in the manifest as `format: corrections`; 404 when a package has none.
  First use: `surface` corrections on the 2023-02 → 2024-12 tape packages (19,439
  Challenger matches whose court surface a tournament-name rule had set to grass;
  repaired and rebuilt 2026-09-10). Reported by a History Pro customer.

### Fixed
- Merged player ids: a merge now repoints the weekly ranking tables too, so
  `/rankings` rows carry the same `player_id` the match records carry, and the
  retired id answers 410 with `merged_into` (see Merged and retired player ids).

## [1.9.5] - 2026-09-09

### Added
- **`GET /matches/{matchId}/prices?cursor=`** — keyset paging past 500 ticks:
  while `meta.has_more` is true, pass `meta.next_cursor` back as `?cursor=` for the
  next (older) page; pages never overlap or skip a tick; anything else is
  `400 bad_cursor`. Mirrors tennis 3123b27f (live 2026-09-09 06:01Z).
- **`Match.live_at`** — the instant our feed last reported the match in play
  (UTC), the closest thing to an actual start time. Null for matches that went
  live before 2026-09-05 or were never observed live. Same commit.
- **`410 Gone` with a `MatchMerged` body** on the ten per-match routes when a
  match id was merged into another record: `error: merged`, `merged_into`
  (the end of the chain, or null), `merged_at`, `detail`. Live since 2026-09-05
  (tennis d131a12f).
- **Tape point `is_unreturned` / `unreturned_kind`** (rally tapes, tennis
  6e7b82f6, 2026-09-05).

### Clarified
- Price ticks are kept for **30 days** and then deleted: an older match answers
  an empty `data` / `prices` array while its market stays mapped — retention,
  not a fault. Stated on both prices endpoints.

## [1.9.4] - 2026-09-09

### Fixed
- **`Price.side`** (per-match and per-market prices endpoints, and the match embed) now
  follows `players.p1` / `players.p2` through our name-verified match-market mapping.
  Until 2026-09-09 it followed the venue's display order, which lists roughly half of
  all pairings the other way round, so on those markets `side: 1` was in fact
  `players.p2`. The mapping is stored, so re-reading any tick - historical included -
  returns the correct side. Reported by a PRO customer cross-checking pre-match prices
  against rankings; mirrors tennis cbd3f647 (live 2026-09-09 04:59Z).

### Clarified
- `Price.mid` is the venue's observed midpoint, never a model estimate; `synthetic`
  describes only `bid`/`ask` (`mid` +/- 0.005 when true); pre-match ticks are
  `synthetic: true` by design because the live book attaches at match start;
  `timestamp` is our observation clock (UTC), not a venue publication time.

## [1.9.3] - 2026-09-04

### Clarified
- **`Match.tournament_id` null cases** restated with the real causes and a
  measured rate: not in our tournament list (UTR), or a match whose
  name matched no single edition in that list. The API now resolves the latter at
  ingest by name + event type + date against the published fixtures, and the
  2026 backlog was backfilled the same day (2,547 rows); ITF null rate went
  from about 25% to about 2.5%. No wire change.

## [1.9.2] - 2026-09-04

### Added (spec catch-up — every one of these has been live on the API; the document lagged)
- **`GET /matches?status=cancelled`** is now in the `status` enum, with what it
  covers (feed-cancelled, walkover with no stated winner, postponed and never
  played), its tier (BASIC or any History plan, like `completed`), and the one
  restriction: it pages with `limit`/`offset` and refuses `updated_since`.
- **`tournament_id=`** filter on `/matches` (every status) and `/history/matches`
  — the stable id each match row carries and `/tournaments` publishes. The
  description states there is no separate edition/occurrence id: one edition
  is `tournament_id` plus a `from`/`to` window, and matches with a null
  `tournament_id` (tournament not yet catalogued) fall outside the filter.
- **Change feed on `/matches`**: `updated_since=` / `cursor=` parameters and the
  `meta.next_cursor` / `meta.watermark` fields, with the at-least-once and
  no-`from`/`to` rules.

### Clarified
- `meta.has_more` says how to enumerate a filtered set completely (page
  `offset` by `limit` until false) and that `total` is null on the terminal
  listings, so `has_more` is the only end-of-data signal there.
  Asked by a Basic customer on Discord; no wire change.

## [1.9.1] - 2026-09-02

### Clarified
- **`Player.ranking` / `Player.ranking_points`** now say what they are: the
  official singles ranking POSITION (the ordinal), ATP table for men and WTA
  table for women chosen by the player, refreshed ahead of each match the
  player has with us, `null` when no ranking is held, and always the CURRENT
  record even on historical matches (`/rankings?as_of=` is the as-of surface).
  Asked by a Basic customer; no wire change.

## [1.9.0] - 2026-09-02

### Added
- **`has_analysis` and `has_market` on `Match`** — two booleans on every row of
  `GET /matches` and on the detail, every tier. They carry the same fact the
  per-match endpoints answer 404 about, so a slate is filtered in one call
  instead of one 404 per match. Shipped to production 2026-09-02.
- **Distinguishable absence on `GET /matches/{matchId}/analysis` and
  `GET /markets/{matchId}/prices`.** The status stays `404` (unchanged, and
  shipped clients branch on it), but the body now says which absence it is:
  `{"error":"not_found"}` for an id that does not exist, and
  `{"error":"no_analysis"|"no_market","match_id":…,"coverage":"none","detail":…}`
  for a real match we hold nothing for — the same `coverage: "none"` vocabulary
  `/matches/{matchId}/statistics` already uses in its `200`. New `error` codes
  `no_analysis`, `no_market` documented on the `Error` schema.

## [1.8.0] - 2026-09-01

### Added
- **`GET /history/archive/matches/{archiveId}/tape`** (`getArchiveTape`) — the
  RECONSTRUCTED 2013–2022 point-by-point tape for one archive result: the score
  sequence behind the published result: reconstructed point sequences, no
  capture timestamps. Shipped to production 2026-09-01; the spec was the last place it
  was missing. Tier: core ULTRA, **or any active History plan including
  Starter** (which opens it on a FREE core key). The archive RESULT stays on
  BASIC, so core BASIC and core PRO read the result and are refused the tape —
  `403 upgrade_required` carrying `capability: archive_tape`.
- **`ArchiveTape` schema.** Same envelope as `HistoryTape` so one parser reads
  both halves of the tape product, with the differences that are true: `match`
  is the winner/loser-shaped archive row (rows are WINNER-FIRST, not p1/p2),
  `profiles` is always `[]`, and `meta` carries `archive_match_id` rather than
  `match_id` — an archive id is not a match id, and passing one to the other's
  routes resolves a different, real record without erroring. Rows are
  `HistoryTapeRow`, reused unchanged.
- **`kind=archive_tape` on `/history/packages` and `/history/packages/{period}`,
  and on `HistoryPackage.kind`.** Ten per-year bulk files, `period` 2013 through
  2022, JSONL + CSV, all `ready`. The JSONL record is byte-for-byte what the
  per-match endpoint returns; the CSV is the flat per-row view keyed on
  `archive_match_id` and deliberately carries no `timestamp`,
  `win_probability_p1` or `danger` column. A SEPARATE gate from the per-match
  tape: ULTRA, a History Pro/Business subscription, or an active one-off package
  window — a Starter grant reads tapes one at a time and does not download years
  of them. **Core PRO carries neither gate.**

### Changed
- **`info.description` states the provenance and the coverage, thin spots
  included.** Nobody watched these matches: `timestamp`, `win_probability_p1`
  and `danger` are null on EVERY row and cannot be filled in later — the
  production table has no timestamp column at all, so this is a structural fact
  and not a convention. That is the opposite of the 2023→now tape, which is our
  own recording, where the rows we actually watched carry a real clock and most
  of them a model probability. The corpus is 97,901 matches / 14,340,663 rows,
  seasons **2013–2022 only**: 977,903 archive results from 1968–2012 have no
  tape and never will. Coverage of the era is 19.3% overall and 44.9% of
  tour-level play — main-draw tour buckets 91.6–98.7%, ATP Challenger main
  55.3% and Challenger qualifying 33.6%, slam QUALIFYING 16.0% (ATP) / 18.1%
  (WTA), ITF and futures effectively zero (25 of 116,575 ATP futures). Stated
  together, because a strong number published without its thin counterpart sells
  a corpus nobody has.
- **`ArchiveTape.meta.coverage` names the measured split rather than glossing
  the label.** `reconstructed_partial` (3,594 matches) has TWO causes and does
  not say which: 3,038 are point-granular tapes of matches that genuinely
  stopped early (3,027 retirements, 11 defaults) — the larger cause — and the
  other 556 carry the label only because their tape is per-GAME. Read
  `granularity` and the match's own score, not the label, when the question is
  whether the whole match is there. `granularity` is `point` on 99.4% of the
  corpus; the 556 `game` tapes are 555 in 2013 and one in 2014.
- **`Coverage` says where its vocabulary stops.** It describes the 2023+ tape;
  the archive tape reuses two of its five values and derives
  `reconstructed_partial` differently.
- **`ArchiveMatch` points at the tape**, and `GET /history/archive/matches/{archiveId}`
  says the RESULT stays on BASIC either way.
- The plain-HTML reference gains an FAQ entry — "Is there point-by-point data
  before 2023?" — and the history FAQ, `llms.txt` digest and README plan summary
  carry the same numbers, so an answer engine reading any one of them gets the
  corpus, the null clock and the coverage floor together.
- `info.version` is now `1.8.0`.

## [1.7.2] - 2026-08-23

### Changed
- **`status` on Match now documents the lifecycle rule.** `completed` is
  asserted only for a match we observed being played or whose match-winner
  market settled decisively; a closed market alone never finishes a match.
  `cancelled` with `event_status: null` means positive evidence the match
  was not played as scheduled (the market settled void) and no stated reason
  for why — `outcome` / fixture `reason` stay null rather than guessed, and
  the row upgrades to a completed walkover if a `Walk Over` with a stated
  winner lands later. Before 2026-08-23 a void market closure completed the
  match and stamped `Finished`; those rows were corrected. No field added or
  changed type — prose only.
- `info.version` is now `1.7.2`.

## [1.7.1] - 2026-08-19

### Added
- **`event_status_updated_at` on Match.** Nullable ISO-8601 UTC (`Z`)
  timestamp, right after `event_status`: when `event_status` last CHANGED —
  the instant WE recorded the walkover / retirement / cancellation /
  postponement / suspension (or its clearing), not when the tournament desk
  did. It is the field to measure our admin-status latency with.
  Bumps only on a change of value (a re-read of the same status never moves
  it; a clear back to null does). Null while `event_status` has never changed
  since the field was introduced (2026-08-19) — never backfilled, never
  guessed. Inherited by every schema built on Match (`MatchDetail`,
  `HistoryMatch`). Additive only — no existing field moved or changed type.

### Changed
- `info.version` is now `1.7.1`.

## [1.7.0] - 2026-08-18

### Added
- **`basis` on `GET /matches/{matchId}/points` responses.** `live` |
  `reconstruction` — which base served the page. Live capture is inherently
  partial: the stream serves what arrived while the match ran, and the
  match-closing point never streams live. For a COMPLETED match where a
  measured-complete recorded point sequence exists, the endpoint now serves
  that complete sequence instead, projected into the same point-frame shape
  — love-love opener through the match-closing point, `seq` contiguous
  `1..N`, `quality` `clean` — and says so with `basis: "reconstruction"`.
  Every other case (every live match, and any completed match without a
  measured-complete recorded sequence) stays `basis: "live"` — the persisted
  stream rows, byte-for-byte what was served before. Completeness beats the
  partial live capture WHOLESALE — the two sequences are never interleaved
  (they share no key, so any merge would fabricate an order), the same rule
  `?points=complete` follows on the history read. On projected frames `ts`
  is null on every row: the recorded sequence carries no per-point clock and
  none is fabricated (`LivePoint.ts` now documents this). `after_seq`
  pagination and `seq` dedup work identically on either basis, but the two
  bases are different sequences: after a match completes and flips to
  `reconstruction`, re-read from `after_seq=0` rather than resuming a live
  cursor into it. Additive only — no existing field moved or changed type.

### Changed
- `info.version` is now `1.7.0`.

## [1.6.0] - 2026-08-18

### Added
- **The three-valued `draw` field on Match.** `singles` | `doubles` | null —
  same vocabulary as the new `?draw=` filter, decided by one shared
  definition, so filter and field cannot disagree. Evidence order: a
  doubles-team participant proves doubles over any event type; otherwise the
  stated event type decides. Null means neither says anything — no stated
  event type, or a team tie (Davis Cup / BJK Cup / United Cup class), where
  one event type covers both singles and doubles rubbers and we will not
  guess which this is. Null is NOT singles. `is_doubles` stays for
  compatibility and is now documented as LOSSY, with its evidence order:
  false also covers "unknown", which is not a claim of singles — prefer
  `draw`, whose null says so honestly.
- **`?draw=singles|doubles` on four listings** — `GET /matches`,
  `/history/matches`, `/tournaments` and `/fixtures`: the axis the `tour`
  filter deliberately collapses; the two compose (`?tour=itf&draw=doubles`
  is the ITF doubles slice). A row whose draw is null matches NEITHER value
  — null is an answer, not a wildcard. An unknown value is a 400 `bad_draw`
  with the allowed values. Two honesty notes carried into the spec: on
  `/tournaments` the answer comes from the event type alone (a tournament
  row has no participants to supply the doubles-team evidence matches
  have), and `?draw=doubles` alone also returns mixed and exhibition
  doubles that no `?tour=` value reaches.
- **`GET /history/coverage`** (BASIC, or any Historical Data API plan) —
  the measured completeness rollup per tour × draw bucket: the numbers to
  read BEFORE choosing what to backtest, in one call instead of paging the
  archive. A prebuilt snapshot rebuilt nightly right after the completeness
  ledger reconverges — never computed at read time — so `as_of`
  (= `built_at`) dates every number and `ledger_max_computed_at` is the
  newest underlying per-match measurement; `503 coverage_unavailable`
  before the first nightly build. Buckets are atp/wta/challenger/itf/juniors
  × singles/doubles plus `other` (team ties, mixed, exhibitions and matches
  with no stated event type — counted, never dropped, so the totals cannot
  lie); a bucket with zero completed matches is OMITTED, never emitted as
  zeros. Each bucket carries the five verifiable numbers (`completed`,
  `any_tape`, `point_complete`, `complete_on_default_read`, `share`), and
  `method` states the full measurement rule so every number carries its own
  definition. As of 2026-08-18: 174,393 completed matches; 91,318
  point-complete on the best basis (52.4%) against 81,196 on the default
  read alone (46.6%); ITF singles 51.1% against ITF doubles 3.5% — do not
  extrapolate a completeness rate across a tour group.
- **`tape.starts_at_love` and `tape.computed_at` on `/history/matches`
  items** (both nullable, present where enabled). `starts_at_love` follows
  the SAME best-basis rule as `points_complete` — true when either measured
  basis opens at the 0-0 state, so if any on-disk sequence opens at love
  you can obtain one that does. `computed_at` is when the ledger last
  measured the match: every field in the tape's measured block is a
  nightly-reconverged cache, and this is the as-of to quote with any of
  them. Null on either means the match has not been measured — never a
  guess.
- **The complete-basis addendum package files.** An affected month's
  manifest may also list
  `tennis_history_points_complete_<period>.jsonl.gz` / `.csv.gz` (marked
  `compression: gzip`; `bytes`/`sha256` cover the compressed bytes —
  exactly the download): for exactly the matches whose complete point
  sequence exists only as the on-disk reconstruction, the same tape
  `?points=complete` serves (reconstruction contract: null timestamps and
  null model fields). The base files keep carrying every match's DEFAULT
  read — already the complete tape for most point-complete matches — and
  are never rewritten by the addendum; their `bytes` and `sha256` values do
  not move.

### Changed
- `info.version` is now `1.6.0`.

## [1.5.0] - 2026-08-17

### Added
- **The as-of Elo tape.** `GET /rankings?system=elo` (ULTRA, both modes) —
  our own computed Elo as point-in-time records: per-player as-of (also via
  `archive_player` for the ~62,000 rated people outside the roster, `tour`
  required there) and a leaderboard (`tour` required — the ATP and WTA walks
  are disjoint; exactly one `surface`, default `overall`; `min_matches`
  default 20 and `activity_weeks` default 52 / max 104, both echoed in
  `meta.coverage.qualified`). Four independent ladders
  (overall/hard/clay/grass), ATP from 1877, WTA from 1968, main tours plus
  challengers plus the futures tier. `rating` always; `rank`
  leaderboard-only; `points` always null; `matches` is the ladder-scoped
  count. `meta.coverage` gains `newest_available`, `players_rated` /
  `players_linked`, `qualified` and the `model` block
  (`publication_lag_days: 14` — a week's results become effective 14 days
  after the week begins, so the failure direction is staleness, never
  look-ahead). The corpus head is frozen at 2026-05-25 and does not
  advance; `elo` is never included implicitly. The free current Elo on
  `GET /players/{id}` is a DIFFERENT scale (~150 Elo of per-player standard
  deviation apart) — never present a rating from one scale against a rating
  from the other. `kind=elo` yearly bulk packages join `/history/packages`.
- **`covers_from_start` on `GET /matches/{matchId}/points`** (bool|null):
  whether the persisted stream opens at the match's 0-0 opener (seq 1 is
  the love-love state) — strictly affirmative; null only when the match has
  no rows at all.
- **The point channel family enters the `/ws-token` vocabulary.**
  `point:match:{match_id}` / `point:slate` are documented as
  `point_match` / `point_slate` in the channel vocabulary, listed only when
  the point feed is enabled server-side and the key's plan carries the
  point surface. A channel named in that response is a promise; a missing
  one will not deliver.

### Changed
- **Measured statistics stop rounding the truth.**
  `MatchStatisticsMeasured` now states: match totals only (no per-set
  measured statistics); absent = not measured while a present 0 is a real
  measured zero; the three coverage tiers with their hard zeros — the
  winners/unforced/forced-errors family historically on ~43% of ATP
  singles, ~24% of WTA singles and ~47% of tour doubles, and NONE of
  Challenger, ITF or juniors (24,552 payloads, 2026-07-31) — and that the
  family has not been available since 2026-07-12 (0 of 4,513
  August payloads carry it, measured 2026-08-17).
- **`errors_total` is documented as the total of FORCED errors**, with the
  evidence (3,766 payload sides, June–July 2026: equals the per-stroke
  error sum in 96.2%; smaller than `unforced_errors_total` in 11.7% of
  sides — impossible for a superset; per-match points accounting closes
  only under the forced reading, median residual 0 over 367 matches).
  Total errors = `errors_total` + `unforced_errors_total`; the `*_errors`
  shot family is the forced-error breakdown, and `groundstroke_errors` =
  `forehand_errors` + `backhand_errors`, a rollup rather than an addition.
- **UTR honesty.** `system=utr` is documented as observed from UTR's public
  search: withheld ratings are ABSENT, never 0; per-player as-of only — no
  listing by design (a table of only the players we happen to track would
  be a fake leaderboard); history since 2026-07-29; and the sweep's
  deliberate rankless / no-Elo (ITF-skewed) bias with its measured
  coverage (2026-08-17, players active in the last 60 days): ITF 931 of
  5,606 (16.6%), Challenger 197 of 1,903 (10.4%), WTA 43 of 573 (7.5%),
  ATP 15 of 525 (2.9%).
- *(recorded retroactively)* On 2026-08-16 the `/ws-token` description was
  expanded in place to teach the push-feed protocol (Centrifugo v2
  connect/subscribe/heartbeat, token-per-reconnect, the SDK `PushStream`
  pointer) without a version bump; this entry is the changelog record of
  that change.
- `info.version` is now `1.5.0`.

## [1.4.0] - 2026-08-16

### Added
- **Live per-point events.** `GET /matches/{matchId}/points` (ULTRA) — the
  live per-point event stream of one match in `seq` order, paged with
  `?after_seq=` (the resume cursor; up to 500 rows per page, continue on
  `last_seq` while `has_more`). It is the REST catch-up for the WebSocket
  `point` frames, which are best-effort with no replay. Per-match
  `pbp_coverage` states honestly whether the match has a true per-point
  stream (`point`) or only the snapshot score path (`game` — `points` empty,
  an answer rather than an error); per-point coverage is never promised
  slate-wide. New schemas `MatchPoints`, `LivePoint` and `PointFrame`; new
  error codes `bad_after_seq` and `points_disabled` (the surface switched
  off server-side).
- **WebSocket `points` signal.** The native `/ws` feed's `signals` array may
  now name `points` to opt into one `point` frame (schema `PointFrame`) per
  persisted point of the subscribed matches. Config-gated, off by default —
  the `subscribed` ack echoes the signals actually active. The push feed
  carries the same frames on their own channel family
  (`point:match:{match_id}`, `point:slate`), deliberately separate from the
  score channels; webhooks gain the matching `point` event (one POST per
  live point, `X-LTAPI-Event: point`). Point frames are events, not states —
  a missed one does not self-correct; recovery is the REST catch-up read.
- **Point-complete tape reads.** `?points=default|complete` on
  `GET /history/matches/{matchId}`: `complete` opts out of
  observed-rows-first precedence and serves a whole-match reconstruction
  WHOLE, in point order, where one exists (`point_winner` on every row, null
  timestamps/model fields per the reconstruction contract); where none
  exists the response is the default read plus `meta.points` — no error.
  Cannot combine with `sequence=clean` (400 `bad_combination`); an unknown
  value is a 400 `bad_points`; where not yet enabled, `complete` answers
  400 `points_read_disabled` rather than silently serving the default. The
  tape's `meta.points` block (schema `PointsMeta`) reports the measured
  point-completeness of exactly the sequence returned — computed at read
  time, per match, never a stored blanket claim.
- **Point-completeness on the listing.** `HistoryMatch.tape` gains
  `points_complete` (bool|null — the nightly ledger's best-basis verdict;
  null means not yet measured, never a guess) and `completeness`
  (0..1|null), and `GET /history/matches` gains the
  `?points_complete=true|false` filter (applied after the page is cut,
  exactly like `?coverage=`; anything but true/false is a 400
  `bad_points_complete`).

### Changed
- **Model win-probability copy tells the truth about density.** The plan and
  FAQ copy no longer claims the tape carries the model win-probability "at
  every point" / "per point": the model stamp is best-effort and rides the
  rows where the model ran — `meta.model_rows` is the count, and null is the
  honest value elsewhere. The current-score snapshot is described as
  overwritten on every score commit, not "on every point".
- `HistoryTapeRow.point_winner` is documented on `?points=complete` rows as
  well as `?sequence=clean` (there the served order IS point order).
- `info.version` is now `1.4.0`.

## [1.3.1] - 2026-08-07

### Added
- **`kind=rally` bulk packages documented.** The `/history/packages` `kind`
  enum gains `rally` — the charted rally corpus (shot-by-shot) as YEARLY
  exports, ULTRA, `period` = `YYYY` like `archive`. The kind has been live
  in the API (it shipped alongside the per-match rally endpoints); the spec
  simply did not list it. Additive only: the enum, the `HistoryPackage.kind`
  field, and the package-shape prose now match the served surface —
  `kind` accepts `tape` (default), `rankings` (ULTRA), `rally` (ULTRA)
  and `archive`.

## [1.3.0] - 2026-08-07

### Added
- **Shot-level charting.** `GET /charting/players` (ULTRA) — career
  serve/return profile: serve placement
  (deuce/ad × wide/body/T), return depth and outcomes, net and
  serve-and-volley conversion, clutch break/game/set-point serving and
  returning, winners and unforced errors by wing, rally-length and
  shot-direction tendencies, summed over the player's charted matches
  (`name` keyed, `gender=men|women` disambiguates, ambiguous fragments
  refused with candidates). `GET /charting/matches/{chartingMatchId}`
  (ULTRA) — every stat family for one charted match, both players, per-set
  split. Coverage is curated: 11,646 charted matches back to the 1960s,
  concentrated on the majors, not full-slate.
- **Push-feed token.** `GET /ws-token` (ULTRA): mints a short-lived signed
  token plus the push WebSocket URL and channel vocabulary —
  `match:{match_id}` per-match streams and `slate:all` for every live score
  frame. A separate high-fan-out surface from the native `/ws` feed.
- **H2H stat splits.** On ULTRA, `GET /h2h` adds a per-player `stats` block:
  serve/return/break-point aggregates over the pairing — `archive_serve`
  (serve-side, from 1991) and `current` (2023+, adding return and
  break-point conversion, aces and winners), each with
  `meetings_with_stats`.
- **Abuse throttle documented.** The 429 family now documents all three body
  shapes: the per-minute limit (`rate_limited` with `upgrade_url`/`tier`/
  `price`), the per-day quota (`rate_limited` with `scope: "day"`,
  `limit_per_day` and `resets_at` — an absolute ISO instant), and
  `abuse_throttled` with `retry_at_epoch` — a 24-hour block for clients
  hammering far past their cap, which a well-behaved retry loop never sees.

### Changed
- **2026-08-06 quota grid re-set (recorded here retroactively).** On
  2026-08-06 the daily quotas were cut, with no grandfathering: FREE
  100/day (was 1,000), BASIC 1,000/day (was 10,000), PRO 10,000/day (was
  100,000); ULTRA unchanged at 500,000/day; per-minute limits unchanged
  (30/60/300/600). The shipped 1.2.0 spec text was edited in place on that
  date without a version bump — this entry is the changelog record of that
  change. Older entries below quote the pre-cut grid as it stood then.
- **Tours.** Coverage phrasing is now the five tours everywhere — ATP, WTA,
  Challenger, ITF and juniors — matching the `tour` filter enum
  (`atp, wta, challenger, itf, juniors`).
- **WebSocket copy.** The subscribe frame is documented as
  `{"topics":["live-scores"]}` (+ optional `signals`) — the previously shown
  `action` key is not read by the server. Score frames are documented as
  carrying the ULTRA model fields (`win_probability_p1`, `danger`) live — a
  null means the model had no output for that point. The 2-connections-per-
  key limit is stated.
- `info.version` is now `1.3.0`.

## [1.2.0] - 2026-08-03

### Added
- **Results archive (1968–2022).** The history product now runs in two
  continuous, non-overlapping halves: the point-by-point tape (2023→now) and
  the results archive (1968–2022). Four new endpoints, all BASIC (or any
  Historical Data API plan): `GET /history/archive/matches` (winner/loser-
  shaped results — ATP and WTA, main draws, qualifying and the ITF/futures
  tiers, 1968 through 2022, with final score, seeds, ranks at the time;
  filters `tour`, `name`, `from`/`to`, `round`, `level`; its own id space;
  `event_date` is the TOURNAMENT START date; ends 2022-12-31, exactly where
  the tape begins), `GET /history/archive/matches/{archiveId}` (one result,
  with per-match serve statistics where the era recorded them — null before
  1991 mostly, never synthesised), `GET /history/archive/players` (bios +
  career-high rank and the week it was first reached), and
  `GET /history/archive/career` (career aggregates — sums and ratios of sums
  only; `serve.matches_with_stats` states the serve-stat coverage). New
  schemas `ArchiveMatch`, `ArchivePlayer`, `ArchivePlayerBio`,
  `ArchiveCareer`.
- **Head-to-head.** `GET /h2h?p1=&p2=` (BASIC, or any History plan): the
  record between two players across both halves of the product. Name-keyed;
  an ambiguous fragment is refused with the candidate list
  (`400 ambiguous_name`); totals count meetings with a known winner and
  `undecided` counts the rest; every meeting carries `outcome` so walkovers
  and retirements can be excluded. New schema `HeadToHead`.
- **Rally construction.** `GET /rally/matches`,
  `GET /rally/matches/{rallyMatchId}` and
  `GET /history/matches/{matchId}/rally` (all ULTRA): shot-by-shot charted
  data — serve direction, every stroke with wing/direction/depth, rally
  length, how the point ended. Its own id space (`rally_match_id`);
  `404 not_charted` distinguishes "we hold the match but nobody charted it"
  from "no such match". New schemas `RallyMatch`, `RallyPoint`, `RallyShot`.
- **Tournament catalogue.** `GET /tournaments` and
  `GET /tournaments/{tournamentId}` (FREE): the stable id space
  `Match.tournament_id` joins, with `city`/`country` from a curated table and
  `category` only where the catalogues agree unambiguously — never derived
  from the name. New schema `Tournament`.
- **Rankings listing mode.** `GET /rankings` without `player` (PRO) returns
  the FULL published table in rank order for exactly one `system` — rows
  carry `player_name` as published and a null `player_id` outside our roster,
  so a top-N has no silent holes; `meta.coverage.effective_date` names the
  week served; `utr` has no listing. Per-player as-of records stay ULTRA.
  `RankingRecord` gains `player_name`, `previous_rank` (ATP/WTA) and
  `rank_movement` (ITF).
- **List filters.** `/matches` gains `player` (repeatable, max 50,
  either-participant), `country` (IOC-style lowercase 3-letter codes — NOT
  ISO-3166), `from`/`to` (UTC day boundaries, every status) and keeps `tour`;
  `/history/matches` gains `tour`, `player` and `country` alongside its
  existing `from`/`to`/`coverage`.
- **Match fields.** `Match` gains `tour` (the same vocabulary as the filter,
  null never guessed), `tournament_id`, `round_code` (controlled vocabulary
  `F`…`ER`, null when unrecognised), a documented `event_status` enum
  (`Retired` | `Cancelled` | `Walk Over` | `Postponed` | `Interrupted`, with
  the null-ambiguity caveat) and `withdrew` (1|2 on `Retired`/`Walk Over`,
  withdrawer = loser by rule); `winner` is now served for the full archive
  age.
- **Fixture fields.** `Fixture` gains `start_time` (null until the order of
  play assigns a time), `player1_id`/`player2_id` (exact-key roster
  resolution, never a name match) and `round_code`.
- **Tape additions.** Clean-sequence tape rows gain `point_winner` (derived
  from single-point transitions, never guessed; absent on raw); the tape
  detail gains a top-level `tiebreaks` array (observed terminal tiebreak
  scores per 7-6 set) and `meta.model_rows`; the history listing's `tape`
  object gains `model_rows`.
- **Archive bulk packages.** `/history/packages` and
  `/history/packages/{period}` gain `kind=archive` — the results archive
  (1968–2022) as YEARLY exports (`period` = `YYYY`), gzipped, alongside the
  monthly tape packages; the file manifest documents `compression`.
- **Statistics `final`.** The in-play statistics coverage vocabulary gains
  `final` — the closing figures of a completed match; a finished match cannot
  be "stale", so `age_seconds` is null there.

### Changed
- `info.version` is now `1.2.0`; `info.description` states the two history
  halves and the updated tier deltas (tournaments on FREE, the archive family
  and `/h2h` on BASIC/History plans, the rankings listing on PRO, rally and
  per-player as-of rankings on ULTRA).

## [1.1.0] - 2026-08-02

### Added
- **Usage endpoint.** `GET /usage` (FREE — any tier): your own durable daily
  usage vs quota — tier, limits, today's calls and a 30-day history. Calls to
  it are quota-exempt. New schema `Usage`.
- **As-of rankings.** `GET /rankings` (ULTRA): ranking records as they stood on
  a date — `player` (required, repeatable, max 50), `as_of`, and `system`
  (`atp`, `wta`, `itf_jt`, `itf_mt`, `itf_wt`, `utr`). Systems are never
  collapsed into a single "rank"; UTR carries a rating with null rank/points.
  `meta.coverage.oldest_available` gives the earliest date each system can
  answer for. New schemas `RankingRecord`, `RankingListMeta`.
- **In-play match statistics.** `GET /matches/{matchId}/statistics` (ULTRA):
  two families, deliberately never merged — DERIVED (rebuilt from the
  point-by-point record: hold/break %, break points, service & return points)
  and MEASURED (counted during the match: aces, double faults, the serve split,
  winners/unforced errors). Each family carries its own `coverage`, `as_of`
  and `age_seconds`; absent measured fields are omitted, never zero-filled;
  `coverage: none` on both families is a 200 with null `players`, not a 404;
  a divergence guard withholds measured values when the families disagree.
  New schemas `MatchStatistics`, `MatchStatisticsSide`,
  `MatchStatisticsMeasured`, `MatchStatisticsFreshness`,
  `MatchStatisticsFamily`.
- **Webhooks.** `POST /webhooks`, `GET /webhooks`,
  `DELETE /webhooks/{webhookId}` (ULTRA, direct keys only): we POST the same
  frames the WebSocket sends to your HTTPS endpoint. Deliveries carry
  `X-LTAPI-Signature` (`sha256=<hex>` HMAC-SHA256 over the raw body),
  `X-LTAPI-Timestamp` and `X-LTAPI-Event`; up to 3 webhooks per key
  (`409 webhook_limit`); auto-disable after 25 consecutive failures. The
  signing secret is returned exactly once, on the 201. New schema `Webhook`.
- **Bare price ticks.** `GET /matches/{matchId}/prices` (PRO): recent ticks of
  the mapped match-winner market without the market wrapper — `limit` caps at
  500, `minutes` bounds the lookback, 404 when the match has no mapped market.
- **Tape coverage and sequence.** `/history/matches` gains `?coverage=` (items
  are now `HistoryMatch` — `Match` plus a `tape` coverage object);
  `/history/matches/{matchId}` gains `?sequence=raw|clean`, documents that it
  works on a LIVE match, and its `meta` now carries `coverage`,
  `point_source`, `raw_rows`, `unique_states` and `sequence`. Tape rows are
  now the explicit `HistoryTapeRow` (null `timestamp` marks a reconstructed
  row). New schemas `Coverage`, `HistoryMatch`, `HistoryTapeRow`.
- **Rankings packages.** `/history/packages` and `/history/packages/{period}`
  gain `?kind=tape|rankings` (default `tape`) and the listing gains
  `?year=YYYY` for the year-archive view; `HistoryPackage` documents the
  `kind` field and that JSONL is one line per match while CSV is one row per
  point.
- **List meta.** `ListMeta` now declares `total` (nullable — null when the set
  cannot be counted cheaply) and `has_more` (page on this, not on `count`).
- **Error hints.** `Error` now declares `detail` (human-readable explanation)
  and `allowed` (accepted values on a rejected enumerated parameter).
- **Price provenance.** `Price` gains `price_source` and `synthetic`, so a
  quote synthesised from mid is never mistaken for a live order book.
- **Profile provenance.** The `Analysis` profile (and `ModelProfile`) gains
  `stage` (`pregame` | `live` | null = unknown), `model_version`, and — on
  `Analysis` — `input_state`, the score an in-play forecast actually saw.
- **CORS documented.** `info.description` now states that the REST surface
  sends `Access-Control-Allow-Origin: *` (GET/OPTIONS, no credentials mode)
  and that a FREE key in browser code is acceptable while a paid key belongs
  server-side.
- **WebSocket subscribe frame.** `info.description` now shows the full
  subscribe frame keys — `action`, `topics` and the optional `signals` list.

### Changed
- `info.version` is now `1.1.0`.
- `GET /matches/{matchId}/score` documents that it is a point-in-time
  snapshot, pointing at `/history/matches/{matchId}?sequence=clean` for the
  sequence of states and `/matches/{matchId}/statistics` for in-play
  statistics.

The entries below were previously listed as Unreleased and ship in this
release.

### Added
- **History endpoints documented.** `/history/matches/{matchId}` (the full
  point-by-point tape with the per-point model win-probability — BASIC, or
  Historical Data API Starter+), `/history/packages` and
  `/history/packages/{period}` (pre-built monthly bulk downloads, manifest +
  `?format=jsonl|csv` — PRO, Historical Data API Pro+, or a one-off package
  pass), plus the `from`/`to` date-range filter and the 400/403 responses on
  `/history/matches`. New schemas `HistoryTape`, `ModelProfile`,
  `HistoryPackage`. Purely additive.
- **Concrete plan deltas.** `info.description` now states exactly what each
  tier adds over the one below it, with its rate limits (FREE 30/min ·
  1,000/day; BASIC 60/min · 10,000/day; PRO 300/min · 100,000/day; ULTRA
  600/min · 500,000/day), and documents the standalone Historical Data API
  plans (Starter / Pro / Business / one-off passes). `/matches` documents that
  `status=completed` requires BASIC — the gate was always enforced, just not
  written down.
- **WebSocket break-point signals.** The `/ws` subscribe frame now documents an
  optional `signals` array; naming `break_point` opts the connection into two new
  frames — `break_point` (schema `BreakPoint`) the instant a break point arises
  and `break_point_result` (schema `BreakPointResult`) when it resolves. Both are
  ULTRA-only and purely additive: an existing subscriber that sends no `signals`
  sees exactly the frames it saw before. Documented in `info.description`, the
  two new component schemas, and the rendered reference.
- **FREE tier.** Self-serve with no card at <https://livetennisapi.com/subscribe/free>
  (30 req/min, 1,000 req/day). Covers live and upcoming matches, scores, players and
  fixtures — the six endpoints now tagged `(FREE)` in their summary. Purely additive:
  no endpoint, field, or type changed, and every paid tier keeps exactly the access it
  had. `/history/matches` remains BASIC; market prices stay PRO; analysis, live model
  fields and the WebSocket feed stay ULTRA.
- `operationId` on all 12 operations, so generated clients get stable method names.
- `info.contact`, `info.license` (MIT) and `info.termsOfService`.
- Redocly lint + a structural contract check in CI.
- Rendered reference published to <https://docs.livetennisapi.com>.

### Changed
- **Rendered reference: correct plan labels + plans/FAQ pages.** The tier
  parser labelled `GET /matches/{matchId}` as ULTRA (highest-tier-wins scan
  over "(FREE; +market PRO, +analysis ULTRA)") and did not recognise FREE at
  all, so every FREE endpoint showed "Plan required: —". It now takes the
  first tier named. The Plans section gained the FREE row, per-tier daily
  caps, the standalone Historical Data API plans (Starter / Pro / Business /
  one-off passes), the Break-point Alerts plans (Free vs Pro), and a FAQ
  ("How much data can I access on each plan?", "How far back does history
  go?", "What's in the point-by-point tape?"). Operation descriptions are now
  rendered, and `llms.txt` mirrors all of it.
- `info.title` is now `Live Tennis API`, matching the product name.
