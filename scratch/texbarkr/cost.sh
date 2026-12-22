#!/bin/bash
# frames per second of ./build/morningside (video_match-free, needs xvfb-run) looking over a leaf bed: costs of 60 and 1260 frames
S=/tmp/claude-0/s/948675706019/scratchpad; for n in 60 1260 60 1260; do a=$(date +%s.%N); xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 1024 --shots $S/texbarkr/cost.txt $S/texbarkr/cost_out --size 1920 1080 --frames $n > /dev/null 2>&1; b=$(date +%s.%N); echo "$1 frames $n: $(echo "$b - $a" | bc 2>/dev/null || python3 -c "print(round($b-$a,2))") s"; done
