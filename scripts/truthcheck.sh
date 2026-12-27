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
