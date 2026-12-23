#!/bin/bash
# waits for the statue and ground jobs, then solves the gate frames with the new gate
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66; . $S/env.sh; export POSES=$S/poses_pool.json
while pgrep -f "blender/alma.py" >/dev/null || pgrep -f "slot python3 tools/cook_world.py $S/raw assets/world" | while read p; do [ "$(readlink /proc/$p/cwd)" = /home/user/columbiauniversityopus66 ] && echo x; done | grep -q x; do sleep 3; done
$S/slot python3 tools/video_match.py solve $S/sv2.jpg "0 -126.4 -104.9 3 5" "4 -126.2 -105.2 -29.3 6.7" "20 -124.7 -105.1 71 13" "2 -126.4 -104.9 -5 6" "24 -126.4 -104.9 25 8" "26 -126 -104.9 2 6" "28 -123 -104.9 0 6" "2176" "168 0 -121 -12 5" "192 10 -92 150 8" "228 -12 -58.5 -5 8" "204 -14 -86 125 8" 2>&1 | grep -i "solved\|error"
