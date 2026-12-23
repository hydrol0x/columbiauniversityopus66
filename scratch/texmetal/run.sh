#!/bin/bash
# run.sh set out list
export REPO=/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa087758f8f864a23
python3 /tmp/claude-0/s/948675706019/scratchpad/texmetal/$1.py /tmp/claude-0/s/948675706019/scratchpad/texmetal/$2 $3 2>&1 | tail -8
