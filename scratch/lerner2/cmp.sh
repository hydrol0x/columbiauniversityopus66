# cmp.sh OUTDIR VIEW... : film | ours, with the private cameras
. /tmp/claude-0/s/948675706019/scratchpad/env.sh; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-aa5a09ed6578a3aa7; o=$1; shift; mkdir -p $o; timeout 235 $SLOT python3 $S/lerner2/f2.py pair $o "$@" 2>&1 | tail -4
