#!/bin/sh
# After the first tier is cooked, before the rest: does the engine find everything it wants in a cooked world? What is made only while a world is built, and not written into the blocks, leaves an empty list behind, and the engine falls over it at the first
# thing of that kind (the twigs of bare crowns, 30 December) or, in a browser, reads on past its end without a word. So a second engine that looks at the length of every list before it reads (-D_GLIBCXX_ASSERTIONS) draws a short round of small pictures from
# the blocks: bare and full crowns, blossom, night, rain, snow, street and rooms. It says which list it was and where, and nothing of how the pictures look. Six minutes to build the first time, then some four a tier.
#   tools/check_cooked.sh [TIERS]        "1" if nothing is said; from build-web/cookedN; ends with 0 and "in order", or with 1 and the line in the source. BUILD: another folder for that engine
set -e
cd "$(dirname "$0")/.."; X=; [ -n "$DISPLAY" ] || X="xvfb-run -a"; B=${BUILD:-build/checked}
cmake -S . -B "$B" -G Ninja -DARCH=native "-DCMAKE_CXX_FLAGS=-D_GLIBCXX_ASSERTIONS -g1" > /dev/null; ninja -C "$B" > "$B/log" 2>&1 || { tail -5 "$B/log"; exit 1; }
T=$(mktemp -d); cat > "$T/round.txt" <<R
bare at:0115-1200:clear 0 -98 1.7 90 2 62
bare_night at:0115-2100:overcast 0 -98 1.7 270 4 62
blossom at:0422-1000:fair -40 -98 1.7 180 4 62
summer at:0701-1800:clear 60 -60 1.7 200 4 62
shedding at:1105-0900:broken 0 -20 6 270 -4 62
rain at:1003-1900:rain 0 -98 1.7 0 0 62
snow at:0110-1500:snow 0 -98 1.7 90 0 62
white at:0120-0800:white -118 100 1.7 100 5 62
street at:0501-1300:clear -118 392 1.7 100 5 75
above at:0115-1400:clear -60 700 75 295 -28 60
cafe at:0501-1300:clear -61.9 -203 41.8 270 -4 55
cafe_night at:0115-2200:clear -61.9 -203 41.8 270 -4 55
R
bad=0; for t in ${1:-1}; do if $X "$B/morningside" --tier $t --cooked build-web/cooked$t --tex 128 --size 320 180 --frames 2 --shots "$T/round.txt" "$T/out$t" > "$T/$t.log" 2>&1 && [ "$(ls "$T/out$t" | wc -l)" = 12 ]; then echo "tier $t: in order"
    else bad=1; echo "tier $t: NOT IN ORDER"; grep -E "Assertion|this is a world|crashed|damaged|another version" "$T/$t.log" | cut -c1-300; at=$(grep -o 'morningside(+0x[0-9a-f]*' "$T/$t.log" | cut -d+ -f2 | head -9); [ -z "$at" ] || addr2line -Cfpe "$B/morningside" $at | grep -v "?? ??" | cut -c1-200; fi; done
rm -r "$T"; exit $bad
