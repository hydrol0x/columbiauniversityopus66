cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a4ca3d5e7fca5c35f
. /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json; C=/tmp/claude-0/s/948675706019/scratchpad/chapelcourt
sv(){ o=$1; shift; timeout 119 python3 tools/video_match.py solve $C/$o "$@"; }
