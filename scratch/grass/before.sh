#!/bin/bash
G=/tmp/claude-0/s/948675706019/scratchpad/grass; cd $G/basetree; B=$(ls build/morningside morningside 2>/dev/null | head -1)
xvfb-run -a -s "-screen 0 1280x800x24" ./$B --tex 1024 --shots $G/film.txt $G/before --size 960 540 --frames 6
xvfb-run -a -s "-screen 0 1280x800x24" ./$B --tex 512 --shots $G/motion.txt $G/before/mo --size 640 360 --frames -1
