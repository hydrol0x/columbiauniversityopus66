#!/bin/bash
# all.sh: build, checks, guard views of my tree
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ae0b6a7369368ad07; . $S/env.sh; export POSES=$PWD/poses_mine.json
$SLOT ninja -C build 2>&1 | grep -E "error|FAILED|warning: unused"; rm -rf $S/seasons/m4; mkdir -p $S/seasons/m4
$SLOT xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $S/seasons/base.txt $S/seasons/m4 --size 960 540 --frames 6 </dev/null 2>&1 | grep -iE "error|missing"
python3 $S/seasons/cmp.py $S/seasons_ref/out $S/seasons/m4; $SLOT $S/seasons/chk.sh; date -u; echo ended
