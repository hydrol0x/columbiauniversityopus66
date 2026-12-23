#!/bin/bash
# shot.sh OUTDIR "lines"
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ab50b650a88b29f02; S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; mkdir -p $S/railings/$1; printf "%b" "$2" > $S/railings/$1.txt
timeout 115 $S/slot xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex ${TX:-512} --shots $S/railings/$1.txt $S/railings/$1 --size ${SZ:-1280 720} --frames 6 2>&1 | grep -vE "^\[|^$" | tail -4
ls $S/railings/$1
