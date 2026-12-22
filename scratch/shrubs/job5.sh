#!/bin/bash
# morningside: rank + stills, large size, full textures
S=/tmp/claude-0/s/948675706019/scratchpad; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a0fdb3174ee1dd13a; cd $W; . $S/env.sh; export POSES=$W/poses_mine.json
o=$1; shift; cmake -S . -B build > /dev/null; ninja -C build | grep -E "error|Linking"
xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 2048 --shots $S/shrubs/$o.list $S/shrubs/$o --size 1600 900 --frames 12 > $S/shrubs/$o.shots.txt 2>&1
[ -n "$1" ] && python3 tools/video_match.py rank $S/shrubs/$o "$@" > $S/shrubs/$o.txt 2>&1
exit 0
