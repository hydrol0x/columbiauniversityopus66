#!/bin/bash
# lod.sh L name : preview one LOD into a separate folder without touching assets
A=/tmp/claude-0/s/948675706019/scratchpad/agentB; mkdir -p $A/lod$1 $A/junk; echo -n > $A/junk/street_index.txt
STREET_LOD=$1 STREET_PREVIEW=$A/lod$1 timeout 116 blender -b --python /home/user/columbiauniversityopus66/tools/blender/street_cars.py -- $A/junk $2 2>&1 | grep -E "rror|line [0-9]|simpl|MODEL"
