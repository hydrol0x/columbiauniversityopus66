#!/bin/bash
# shoot.sh OUT [dry]: renders of the eight places
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-abe7721b2ac920149
python3 $S/weather/shoot.py $S/weather/$1 ${PL:-$S/weather/places8.txt}
