#!/bin/sh
# Every test, five processes at a time (JOBS=8 sh tools/run_tests.sh for eight). Classes that share one build run whole; the others, where each
# test builds its own database, are split into single tests.
# Usage: sh tools/run_tests.sh
cd "$(dirname "$0")/../tests" || exit 1
out=$(mktemp -d)
for f in test_*.py; do
  awk -v m="${f%.py}" '/^class Test/{sub(/^class /,"");sub(/\(.*/,"");c=$0; whole=(c=="TestRealData"||c=="TestSiteData"); if(whole)print m"."c}
    /^    def test_/{t=$2;sub(/\(.*/,"",t); if(!whole)print m"."c"."t}' "$f"
done > "$out/list"
export out
xargs -P"${JOBS:-5}" -n1 sh -c '../.venv/bin/python -m unittest "$1" > "$out/$1.log" 2>&1 || echo "$1" >> "$out/failed"' _ < "$out/list"
awk '/^Ran/{n+=$2} END{print n" tests run"}' "$out"/*.log
if [ -s "$out/failed" ]; then
  while read -r t; do echo "FAILED $t"; cat "$out/$t.log"; done < "$out/failed"
  exit 1
fi
echo "all passed"
