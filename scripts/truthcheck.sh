#!/bin/sh
# truthcheck — pins product facts this repo must never contradict.
#
# Forbids copy that was true once and is now wrong (the pre-2026-08-06 quota
# grid, the old docs URL, personal handles) and requires the current anchors
# to be present. CHANGELOG.md is exempt: its dated entries legitimately quote
# the grid as it stood at the time — and since 2026-09-14 docs/changelog.html is
# that same file rendered, so it inherits the exemption or the rule contradicts
# itself. docs/changelog.atom and docs/changelog.json are the same entries as
# feeds, so they inherit it too. Nothing else generated from the spec is exempt.
set -eu
cd "$(dirname "$0")/.."

files=$(git ls-files | grep -vE '^CHANGELOG\.md$|^docs/changelog\.(html|atom|json)$|^scripts/truthcheck\.sh$|\.(png|jpg|jpeg|ico|svg|woff2?)$')

fail=0

forbid() {
    pattern="$1"; why="$2"
    hits=$(printf '%s\n' "$files" | xargs grep -niE "$pattern" 2>/dev/null || true)
    if [ -n "$hits" ]; then
        echo "TRUTHCHECK FAIL — $why:"
        printf '%s\n' "$hits"
        fail=1
    fi
}

# Pre-2026-08-06 day quotas.
forbid '100,?000( *(requests?|reqs?|calls?))? *(per |/) *day|100k *(per |/) *day' \
    'stale PRO day quota (PRO is 10,000/day since 2026-08-06)'
forbid '\bfree\b[^.]*\b1,?000\b[^.]* *(per |/) *day|\bfree\b[^.]*\b1k\b[^.]* *(per |/) *day' \
    'stale FREE day quota (FREE is 100/day since 2026-08-06)'

# Wrong or forbidden references.
forbid 'livetennisapi\.com/docs' 'docs live at docs.livetennisapi.com, not livetennisapi.com/docs'
forbid 'bensynapse' 'personal handle in an org repo'
forbid 'midnight UTC' 'the daily reset is the resets_at instant, never "midnight UTC"'

# Phrases that were false, matched case-blind with every run of whitespace read as one space,
# so a sentence wrapped across lines in the YAML or the HTML is still caught. Since 1.13.105.
flat() { tr '\n\r\t' '   ' < "$1" | tr -s ' '; }
forbid_phrase() {
    phrase="$1"; why="$2"
    for f in $files; do
        if [ -f "$f" ] && flat "$f" | grep -qiF -- "$phrase"; then
            echo "TRUTHCHECK FAIL \"$why\": $f says \"$phrase\""
            fail=1
        fi
    done
}
require_phrase() {
    file="$1"; phrase="$2"; why="$3"
    if ! flat "$file" | grep -qF -- "$phrase"; then
        echo "TRUTHCHECK FAIL \"$why\": $file does not say \"$phrase\""
        fail=1
    fi
}

# In-play ticks and the opening tick are kept. Only the other ticks go after 30 days.
forbid_phrase 'kept for 30 days and then deleted' 'in-play ticks are kept, so not every tick is deleted after 30 days'
# Point frames are on for every ULTRA key since 2026-08-16.
forbid_phrase 'ships off by default' 'the points signal is on for every ULTRA key'
# No field carries a signed lag. The serialized lag is the larger distance of the two sides.
forbid_phrase 'negative lag' 'lag_seconds carries no sign'
forbid_phrase 'negative side lag' 'lag_seconds carries no sign'
require_phrase openapi.yaml '`lag_seconds` carries no sign' 'the per-point price route says what lag_seconds holds'
require_phrase openapi.yaml 'the larger of the two sides. It carries no sign' 'PointPrice.lag_seconds says what it holds'
require_phrase openapi.yaml 'The signal is included with ULTRA and on for every ULTRA key.' 'the points signal promise'
require_phrase docs/reference.html 'is included with ULTRA and on for every ULTRA key.' 'the points signal promise'
# A failing webhook pauses since 2026-12-28. Failures disable it only after 24 hours with no success, or after 50
# answers in a row of 401, 403, 404 or 410. Before, 25 failures in a row disabled it. Since 1.13.108.
forbid_phrase 'consecutive failures the webhook is disabled' 'a failing webhook pauses, 25 failures no longer disable it'
forbid_phrase 'after 25 consecutive delivery failures' 'a failing webhook pauses, 25 failures no longer disable it'
require_phrase openapi.yaml 'Failures disable a webhook only after 24 hours with no successful delivery' 'the webhook disable rule'
require_phrase docs/push-feed-and-webhooks.html 'so the webhook paused' 'the troubleshooting section states the pause'
# On a live tape only the newest row can read stale true. Before, every row older than 120 s did. Since 1.13.108.
forbid_phrase 'every row older than that reads true' 'only the newest tape row of a live match can read stale true'
require_phrase openapi.yaml 'Only the newest row of a live match can read true' 'tape row stale describes the match'
# GET /charting/matches lists the charted matches with statistics and maps one match in one call. Since 1.13.108.
require_phrase openapi.yaml 'Pass `rally_match_id` or `source_id` to map one match in one call' 'the charting match list'
# Five PRO features moved to ULTRA on 30 December 2026. A PRO subscription active at the change keeps them. Since 1.13.109.
forbid_phrase '`PRO` — adds match events' 'match events, prices, packages, the listing and player statistics are ULTRA since 30 December 2026'
forbid_phrase 'PRO ($29.99/mo) — adds match events' 'match events, prices, packages, the listing and player statistics are ULTRA since 30 December 2026'
require_phrase openapi.yaml 'A PRO key whose paid subscription was active when the change took effect keeps them while that subscription runs.' 'the five features on ULTRA and the kept PRO customers'
# Men's doubles results of the 2000 to 2020 seasons are served on ULTRA. Since 1.13.109.
require_phrase openapi.yaml "Men's doubles results of the 2000 to 2020 seasons" 'the doubles results archive'
# A rebuild of the charting tables keeps every charting_match_id. Since 1.13.109.
require_phrase openapi.yaml 'A rebuild of the charting tables never changes it' 'stable charting ids'
# The men's doubles table is full depth again from the week of 2026-12-28. Since 1.13.110.
forbid_phrase 'table is about 500 deep' "the men's doubles table is full depth again from the week of 2026-12-28"
require_phrase openapi.yaml 'table is full depth again. The week of 2026-12-28 holds 2,844 rows' "the full men's doubles table"

# This repo states quotas, so the current anchors must be present.
if ! grep -qE '100( *requests?)?/day' openapi.yaml README.md; then
    echo 'TRUTHCHECK FAIL — FREE 100/day not stated anywhere quotas are described'
    fail=1
fi
if ! grep -q 'docs\.livetennisapi\.com' README.md; then
    echo 'TRUTHCHECK FAIL — docs.livetennisapi.com missing from README'
    fail=1
fi

if [ "$fail" -eq 0 ]; then
    echo 'truthcheck OK'
fi
exit "$fail"
