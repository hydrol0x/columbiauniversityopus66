#!/bin/bash
G=/tmp/claude-0/s/948675706019/scratchpad/grass; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ae3cacda2dfa55618
cp build/morningside $G/ms
xvfb-run -a -s "-screen 0 1280x800x24" env PASSTIME=1 $G/ms --tex 512 --shots $G/v5.txt $G/v5 --size 960 540 --frames 8
xvfb-run -a -s "-screen 0 1280x800x24" $G/ms --tex 512 --shots $G/film.txt $G/after --size 960 540 --frames 6
date
xvfb-run -a -s "-screen 0 1280x800x24" $G/ms --tex 512 --shots $G/motion.txt $G/after/mo --size 640 360 --frames -1
date
python3 tools/video_match.py colour 420 684 910 1306 1456 1800 2264 332 > $G/colour_after.txt
date
