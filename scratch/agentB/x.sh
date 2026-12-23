#!/bin/bash
# export without preview
unset STREET_PREVIEW; s=$1; shift; timeout 115 blender -b -t 2 --python /home/user/columbiauniversityopus66/tools/blender/$s.py -- /home/user/columbiauniversityopus66/assets/models "$@" 2>&1 | grep -E "MODEL|rror|line [0-9]"
