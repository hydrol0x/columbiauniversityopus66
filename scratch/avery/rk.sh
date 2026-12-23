#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad8134e1d2de447a1; O=/tmp/claude-0/s/948675706019/scratchpad/avery; S="314 328 336 338 362 744 750 756 760 824 844"
if [ "$1" = old ]; then cp -p build/morningside $O/morningside_new; cp -p $O/morningside_old build/morningside; trap 'cp -p $O/morningside_new build/morningside' EXIT; fi
timeout 300 python3 tools/video_match.py rank $O/rank_$1 $S 2>&1 | tail -16
