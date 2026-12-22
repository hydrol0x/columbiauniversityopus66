#!/bin/bash
G=/tmp/claude-0/s/948675706019/scratchpad/grass; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ae3cacda2dfa55618
ninja -C build 2>&1 | grep -E "error|warning|Linking|no work"
xvfb-run -a -s "-screen 0 1280x800x24" env PASSTIME=1 ./build/morningside --tex 512 --shots $G/v6.txt $G/v5 --size 960 540 --frames 8
xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $G/film.txt $G/after --size 960 540 --frames 6
python3 tools/video_match.py colour 420 684 910 1306 1456 2264 332 > $G/colour_final.txt
./build/morningside --walk tests/walks.txt > $G/walk2.log 2>&1; tail -1 $G/walk2.log
date
