#!/bin/bash
# shoot.sh TAG SEC... : renders the frames into r/TAG
S=/tmp/claude-0/s/948675706019/scratchpad; W=${TREE:-/home/user/columbiauniversityopus66/.claude/worktrees/agent-a45786a44b843a08b}; T=$1; shift; mkdir -p $S/blocks/r/$T; python3 $S/blocks/r/list.py $S/blocks/r/$T.txt "$@"; cd $W; $S/slot xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 1024 --shots $S/blocks/r/$T.txt $S/blocks/r/$T --size ${SIZE:-1280 720} --frames 12 2>&1 | grep -E "street fronts|static|rror|ms|no proto|slot|pod" | head -${LINES_:-12}
