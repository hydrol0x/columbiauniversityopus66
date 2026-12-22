#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; cd $S/sky; MEASURE=1 $S/slot xvfb-run -a -s "-screen 0 1280x800x24" ./before_ms --assets $S/sky/root_before --tex 512 --shots film.txt before --size 640 360 --frames 3
