#!/bin/bash
# What rooms with people cost, two or three trees by turns: run.sh OUT TIER ROUNDS TREE [TREE...]. In every tree: test_only.patch laid on (a clock that stands still, and each place loaded whole before it is timed; never commit it),
# built, and its own world cooked: morningside --cook build-web/cooked 3, then morningside --tex 128 --cooked build-web/cooked3 --cook build-web/cooked TIER. Nothing else may run on the machine; compare round by round, never with another day.
# OUT/T<tree>_<round>.txt: a line "card" for every 30 pictures, two for each place of views.txt, of which the smaller sum counts; and per place its triangles and draws.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); O=$(realpath -m "$1"); T=$2; N=$3; shift 3; mkdir -p "$O"
for r in $(seq "$N"); do k=0; for w in "$@"; do k=$((k + 1)); (cd "$w"; xvfb-run -a env FIXCLOCK=1760547600 NOPICS=1 ES=1 INSTMAP=1 PASSTIME=2 SITSAY=1 ./build/morningside --tier "$T" --cooked "build-web/cooked$T" --tex 256 --size 640 400 --frames -56 --shots "$HERE/views.txt" "$O/T${k}_$r") > "$O/T${k}_$r.txt" 2>&1; echo "tree $k, round $r"; done; done
