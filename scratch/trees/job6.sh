. /tmp/claude-0/s/948675706019/scratchpad/trees/e.sh
date; R=$T/frozen timeout 85 python3 $T/pairs.py hb -f 2 -t 256 36h 46h 58h 434h 436h 1428h; R=$T/now timeout 85 python3 $T/pairs.py ha -f 2 -t 256 36h 46h 58h 434h 436h 1428h; date
