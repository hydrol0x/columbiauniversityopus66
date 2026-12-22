#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a062b9b3c045035b3; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json; D=/tmp/claude-0/s/948675706019/scratchpad/furnald
python3 tools/video_match.py solve $D/u/solved.jpg "1888 -57.1 -142.2 192.4 9.4" "1914 -80.3 -145.4 182.7 8" "1934 -86.9 -148.7 223.7 10.9" "1954 -92.9 -164.6 196.3 37.8" "1958 -92.9 -170.4 263.5 3.8" "2014 -81.2 -191.2 117 12.8" "2016 -80.5 -190.8 161.6 20.2" 2>&1 | tail -20
python3 tools/video_match.py colour 1888 1914 1934 1954 2>&1 | tail -40
