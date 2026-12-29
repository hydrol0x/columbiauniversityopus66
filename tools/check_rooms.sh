#!/bin/sh
# Before every cook: do the rooms take anything away from the outside of their houses, and does anything of the outside stand in an open door? By rays through the world as it is built (src/inside_check.h), some three minutes and 7 GB, no picture is drawn.
#   tools/check_rooms.sh        ends with 0 and "in order", or with 1 and the houses, the materials and the places
# 1. From every place on the walkers' map within 25 m of each house one can enter, under roofs as well, 96 ways: what is there without rooms and gone with them (more than 25 rays). Pictures old | new do not show faults that both have.
#    What it calls lost has to be LOOKED AT, at noon and at night, before it is put back: a ray does not tell a front from an old board that hid a lit room (Law's library, 29 December).
# 2. Through every outside door from 1.3, 2.5 and 4.5 m: boards, fronts and floors of the outside in front of the room's own walls (more than one ray in 25). Three houses are known and only named.
set -e
cd "$(dirname "$0")/.."; X=; [ -n "$DISPLAY" ] || X="xvfb-run -a"; T=$(mktemp -d); echo "golden golden 0 -98 1.7 90 2 62" > "$T/one.txt"; ROOMCHECK=1 $X ${BIN:-build/morningside} --shots "$T/one.txt" "$T/out" > "$T/log" 2>&1 && r=0 || r=$?; grep "^roomcheck:" "$T/log" || { tail -3 "$T/log"; r=2; }; rm -r "$T"; exit $r
