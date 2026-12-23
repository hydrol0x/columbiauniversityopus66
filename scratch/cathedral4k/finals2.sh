#!/bin/bash
# finals2.sh OUT [NOCATH]: the four comparison views, cut free of today's houses in front of the camera
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f2e00db1d2079db; S=/tmp/claude-0/s/948675706019/scratchpad; C=$S/cathedral4k; O=$C/$1; mkdir -p $O; X="$2"
for q in "A 1600 1067 NEARCUT=262" "B 1500 2458 NOTREES=1" "C 1826 1600 NEARCUT=30" "S 1600 1200 A=1"; do set -- $q; $S/slot env $4 $X ./build/morningside --shots $C/g$1.txt $O --size $2 $3 --frames 8 --tex 1024 2>&1 | grep -iE "error|fail" | sort | uniq -c | head -5; done
