#!/bin/bash
A=/tmp/claude-0/s/948675706019/scratchpad/agentB; mkdir -p $A/lod0 $A/lod1 $A/lod2 $A/junk; : > $A/junk/street_index.txt
for p in "1 bus_mta" "2 car_suv" "0 car_suv" "1 car_taxi" "0 van_delivery"; do set -- $p
STREET_LOD=$1 STREET_PREVIEW=$A/lod$1 nice -n 10 timeout 400 blender -b -t 2 --python /home/user/columbiauniversityopus66/tools/blender/street_cars.py -- $A/junk $2 2>&1 | grep -E "rror|line [0-9]"; echo done $p; done
