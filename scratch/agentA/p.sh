#!/bin/bash
# p.sh script.py args : run scratch preview script
PYTHONPATH=/tmp/claude-0/s/948675706019/scratchpad/agentA/pylib timeout 175 blender -b --python $1 -- x "${@:2}" 2>&1 | grep -E "MODEL|Error|error|File|line|^  |INFO|assert" | grep -v Saved | tail -30
