#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a6f2d64f811faa264; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json
python3 /tmp/claude-0/s/948675706019/scratchpad/schermerhorn/cmp.py /tmp/claude-0/s/948675706019/scratchpad/schermerhorn/c6 810 816 848 744
python3 tools/video_match.py rank /tmp/claude-0/s/948675706019/scratchpad/schermerhorn/rank1 744 750 800 812 844
