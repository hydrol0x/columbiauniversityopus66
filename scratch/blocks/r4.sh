#!/bin/bash
# r4.sh TAG VIEW... : renders 4K views into k/TAG (TREE = other tree)
S=/tmp/claude-0/s/948675706019/scratchpad; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a45786a44b843a08b; T=$1; shift; mkdir -p $S/blocks/k/$T; cd $W; python3 $S/blocks/v4.py list $S/blocks/k/$T.txt "$@" 2>&1 | grep -v onnx; cd ${TREE:-$W}
$S/slot $S/blocks/room.sh xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 2048 --shots $S/blocks/k/$T.txt $S/blocks/k/$T --size 3840 2160 --frames 14 2>&1 | grep -E "card|street fronts|^static|rror|draws|pod" | cut -c1-150
