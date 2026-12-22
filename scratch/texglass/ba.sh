#!/bin/bash
# ba.sh LIST NAME : renders LIST with main (before tree, only if missing) and with my tree   (morningside, video_match)
S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; A=/home/user/columbiauniversityopus66/.claude/worktrees/agent-ab7e04f6c18c6f8d2; B=$S/texglass_before
if [ ! -d $S/texglass/$2_b ]; then cd $B; $S/slot cmake -B build -G Ninja . >/dev/null 2>&1; $S/slot ninja -C build 2>&1 | grep -E "error|FAILED|Linking"; $S/slot python3 $S/texglass/mc.py $S/texglass/$1 $S/texglass/$2_b 2>&1 | grep -iE "error|Trace|warn" | head; fi
cd $A; $S/slot ninja -C build 2>&1 | grep -E "error|FAILED|Linking"; rm -rf $S/texglass/$2_a; $S/slot python3 $S/texglass/mc.py $S/texglass/$1 $S/texglass/$2_a 2>&1 | grep -iE "error|Trace|undecl" | head; ls $S/texglass/$2_b $S/texglass/$2_a | wc -l
