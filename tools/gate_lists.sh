#!/bin/sh
# Writes down what the first picture at the gate shows in every tier, for the page's order of loading: build-web/cookedN/gate.txt (packs, squares near, fine and far, maps, by day of the year; tools/web_bundle.py reads it) and
# gate.txt.things (the things; assets/world/gateN.txt is the copy that is kept). Needed after every cook, before the bundle. The engine must be of e7b7e4235 or later: older ones leave out the far squares.
#   tools/gate_lists.sh [TIERS] [OUT]        tools/gate_lists.sh "0 1 2" docs/world/gate_abcdef012       OUT: a folder that gets 0.txt, 1.txt and 2.txt as well
# One tier after another, with nothing heavy beside it: 4 GB each, and without a graphics card 2 minutes for tiers 0 and 1 and 13 for tier 2 (four processors), as it goes through the days of a year. KEEP=1 leaves lists that are there.
# The lists belong to one world: two cooks with the same sums have the same, another world's name packs that may not be there.
set -e
cd "$(dirname "$0")/.."; X=; [ -n "$DISPLAY" ] || X="xvfb-run -a"
for t in ${1:-0 1 2}; do C=build-web/cooked$t; [ -f $C/world.blk ] || { echo "no world for tier $t in $C"; exit 1; }
    if [ -z "$KEEP" ] || [ ! -f $C/gate.txt ]; then rm -f $C/gate.txt $C/gate.txt.things; SIZE="390 180"; [ $t = 0 ] || SIZE="320 180"      # telephones are held sideways (web/sideways.js), and are longer
        printf 'gate golden 0 -98 1.7 90 2 62\ngates %s/gate.txt\n' $C > build-web/gate_view$t.txt; $X build/morningside --tier $t --cooked $C --tex 128 --size $SIZE --frames 2 --shots build-web/gate_view$t.txt build-web/gate_view$t > build-web/gate_view$t.log 2>&1 || { tail -3 build-web/gate_view$t.log; exit 1; }; fi
    echo "tier $t: $(grep -c '^squarefar' $C/gate.txt) far squares, $(grep -c '^square[0-9]' $C/gate.txt) squares, $(grep -c '^pack' $C/gate.txt) packs"; if [ -n "$2" ]; then mkdir -p "$2"; cp $C/gate.txt "$2/$t.txt"; fi
done
