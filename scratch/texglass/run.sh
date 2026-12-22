#!/bin/bash
# run.sh LIST OUTDIR W H : build and render through $SLOT
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ab7e04f6c18c6f8d2; . $S/env.sh; mkdir -p $S/texglass/$2
$S/slot bash -c "ninja -C build 2>&1 | grep -E 'error|FAILED|Linking' ; xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 2048 --shots $S/texglass/$1 $S/texglass/$2 --size ${3:-1920} ${4:-1080} --frames 16" 2>&1 | grep -vE "^n?a?[0-9a-z]+: 0" | tail -${5:-4}
