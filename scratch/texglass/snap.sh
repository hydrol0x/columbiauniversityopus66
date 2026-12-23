#!/bin/bash
# snap.sh : copy of my build that later edits cannot disturb
S=/tmp/claude-0/s/948675706019/scratchpad; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-ab7e04f6c18c6f8d2; D=$S/texglass/snap; rm -rf $D/assets $D/shaders $D/tools $D/tests $D/src; cp -al $W/assets $D/; mkdir -p $D/src; cp $W/src/world.h $D/src/; cp -a $W/shaders $W/tools $W/tests $D/; cp $W/build/morningside $D/build/morningside.new; mv $D/build/morningside.new $D/build/morningside; ls $D/assets | wc -l
