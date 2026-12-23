#!/bin/bash
# go.sh LIST OUT WIDTHxHEIGHT cols width : build, render, sheet
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f2e00db1d2079db; S=/tmp/claude-0/s/948675706019/scratchpad; C=$S/cathedral4k
$S/slot ninja -C build 2>&1 | grep -E "error|FAILED" | head -20; mkdir -p $C/$2; rm -f $C/$2/*.jpg
$S/slot ./build/morningside --shots $C/$1 $C/$2 --size ${3%x*} ${3#*x} --frames 4 --tex 1024 2>&1 | grep -iE "error|no proto|fail|light|cath_part" | sort | uniq -c | head -40
python3 $C/sheet.py $C/$2/s.jpg ${4:-2} ${5:-1000} $(awk -v d=$C/$2 'NF{print d"/"$1".jpg"}' $C/$1)
