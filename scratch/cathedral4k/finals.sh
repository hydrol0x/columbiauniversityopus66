#!/bin/bash
# finals.sh OUT : renders the four views of the comparison with the program built last
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f2e00db1d2079db; S=/tmp/claude-0/s/948675706019/scratchpad; C=$S/cathedral4k; mkdir -p $C/$1
for q in "fA 1600 1067" "fB 1500 2458" "fC 1826 1600" "fS 1600 1200"; do set -- $1 $q; $S/slot ./build/morningside --shots $C/$2.txt $C/$1 --size $3 $4 --frames 8 --tex 1024 2>&1 | grep -iE "error|no proto|fail" | sort | uniq -c | head -5; done; ls -la $C/$1
