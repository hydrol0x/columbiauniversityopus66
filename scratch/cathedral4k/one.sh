#!/bin/bash
# one.sh A|B|C|S OUT [ENV=..]: one comparison view of the program built last, put beside its photograph by fin.py
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f2e00db1d2079db; S=/tmp/claude-0/s/948675706019/scratchpad; C=$S/cathedral4k; O=$C/$2; mkdir -p $O
case $1 in A) q="1600 1067 NEARCUT=262";; B) q="1500 2458 NOTREES=1";; C) q="1826 1600 NOSOUTH=1";; S) q="1600 1200 A=1";; esac; set -- $1 $q $3
$S/slot env $4 $5 ./build/morningside --shots $C/g$1.txt $O --size $2 $3 --frames 8 --tex 1024 2>&1 | grep -iE "error|fail|skip" | sort | uniq -c | head -8
