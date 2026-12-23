#!/bin/bash
# shot.sh OUT LIST [TEX] [W H] [FRAMES]
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-aab7b486a5c4a4244
G=/tmp/claude-0/s/948675706019/scratchpad/groundmat; mkdir -p $G/$1
exec /tmp/claude-0/s/948675706019/scratchpad/slot xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex ${3:-1024} --shots $2 $G/$1 --size ${4:-960} ${5:-540} --frames ${6:-6}
