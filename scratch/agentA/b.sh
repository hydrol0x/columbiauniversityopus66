#!/bin/bash
# b.sh script names... : run a blender model script with numpy on the path
export PYTHONPATH=/tmp/claude-0/s/948675706019/scratchpad/agentA/pylib
cd /home/user/columbiauniversityopus66; s=$1; shift
timeout ${TL:-170} blender -b --python tools/blender/$s.py -- assets/models "$@" 2>&1 | grep -E "MODEL|size|Error|error|File|line|^  |INFO|assert" | grep -v "Saved" | tail -30
