#!/bin/bash
# round.sh DIR LIST [frames for colour]: calibration pair, the views, motion, colour against the film
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ae3cacda2dfa55618; G=/tmp/claude-0/s/948675706019/scratchpad/grass
X="xvfb-run -a -s"; S="-screen 0 1280x800x24"
$X "$S" env GRASS=0 ./build/morningside --tex 512 --shots $G/cal.txt $G/$1/off --size 640 360 --frames 4
cat $G/cal.txt $G/$2 > $G/$1.lst; $X "$S" env DRAWSTATS=1 ./build/morningside --tex 1024 --shots $G/$1.lst $G/$1 --size 960 540 --frames 6
[ -f $G/domotion ] && $X "$S" ./build/morningside --tex 512 --shots $G/motion.txt $G/$1/mo --size 640 360 --frames -1
shift 2; [ -n "$1" ] && python3 tools/video_match.py colour $* > $G/colour_last.txt
date
