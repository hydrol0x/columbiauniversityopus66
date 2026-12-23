#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; WT=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606; C=/tmp/claude-0/-home-user-columbiauniversityopus66/dab9f69e-3205-537a-a294-760f546510f1/tasks/baadjgqcm.output
for k in $(seq 90); do grep -q ^real $C && break; sleep 3; done; grep -q ^real $C || { echo cook not ready; exit 1; }
cp $S/revson/cook/features.json $S/revson/cook/ground.bin $WT/assets/world/; for f in buildings terrain; do cmp $S/revson/cook/$f.bin $WT/assets/world/$f.bin || echo "$f differs"; done
$S/revson/fin.sh "$@"
