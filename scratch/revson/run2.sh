#!/bin/bash
# light lane: cook, then build
S=/tmp/claude-0/s/948675706019/scratchpad; WT=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606; cd $WT; . $S/env.sh
$S/slot python3 tools/cook_world.py $S/raw $S/revson/cook 2>&1 | tail -2
python3 -c "import json;json.load(open('$S/revson/cook/features.json'))" && cp $S/revson/cook/features.json $S/revson/cook/ground.bin assets/world/
$S/slot ninja -C build 2>&1 | grep -E "error|FAILED|Linking"; echo built $(date +%T); $S/slot ./build/morningside --walk tests/walks.txt 2>&1 | tail -6; touch $S/revson/built2
