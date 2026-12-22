#!/bin/bash
# go.sh OUTNAME  (reads lines from stdin)
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ab6b09d27a6f66bde
. /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json
D=/tmp/claude-0/s/948675706019/scratchpad/lewisohn/r_$1; rm -rf $D; mkdir -p $D; cat > $D/list.txt
/tmp/claude-0/s/948675706019/scratchpad/slot xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $D/list.txt $D --size ${W:-960} ${H:-540} --frames ${F:-2} 2>&1 | grep -v "^  *$" | tail -${T:-4}; ls $D
