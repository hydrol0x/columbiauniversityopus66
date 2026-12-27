#!/bin/bash
# Lays every walk and pavement again, in the only order that works, and checks the result: bash tools/lay_walks.sh   (from anywhere; about ten minutes, no graphics)
# 1 lines and surfaces of the campus, bent level with the pavement at the gates, 2 ramps at the crossings (only when ground.bin was cooked anew: a ground.bin that has them is left alone), 3 slabs and flags, 4 joints as the shader draws them
# Tree pits are not needed: src/props.cpp sets them on the finished flags when the game loads, so no list of them is kept here and none can grow old.
set -e; cd "$(dirname "$0")/.."; W=assets/world
python3 tools/paving_plan.py --write | tail -6
python3 tools/level_joins.py --write | tail -1
if [ -e $W/ramps.bin ]; then echo "ramps: there already"; else python3 tools/city_walks.py $W --write | tail -3; fi
python3 tools/paving.py $W | tail -2
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; g++ -std=gnu++17 -O2 -Isrc -Ithird_party tools/slab_check.cpp -o "$T/check" && "$T/check" | tail -2
