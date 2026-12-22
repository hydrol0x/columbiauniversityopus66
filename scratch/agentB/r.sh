#!/bin/bash
# r.sh script names... : export + preview, short log
export STREET_PREVIEW=/tmp/claude-0/s/948675706019/scratchpad/agentB; s=$1; shift
timeout 118 blender -b --python /home/user/columbiauniversityopus66/tools/blender/$s.py -- /home/user/columbiauniversityopus66/assets/models "$@" 2>&1 | grep -E "simplified|PARTS|MODEL|BOX|Error|line [0-9]|rror:|Terminated"
