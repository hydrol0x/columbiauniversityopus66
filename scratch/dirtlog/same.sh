#!/bin/bash
# same.sh save|check: did a job on the rented machine write old sources over mine?
K=/tmp/claude-0/s/948675706019/scratchpad/dirtlog/keep; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-aa4f78b00c00b3412
[ "$1" = save ] && { find shaders src -type f | sort | xargs sha1sum > $K/sums; cp -r shaders src $K/; echo saved; exit; }
sha1sum -c --quiet $K/sums 2>&1 | head -5 && echo "sources compared"
