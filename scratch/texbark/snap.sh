#!/bin/bash
# snap.sh NAME : freeze textures, shaders and program of the worktree so that a queued render is not disturbed by further edits
S=/tmp/claude-0/s/948675706019/scratchpad; R=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a12f263c90ebab3c6; D=$S/texbark/snap_$1; rm -rf $D; mkdir -p $D/assets $D/build; for f in $R/assets/*; do b=$(basename $f); [ $b = textures ] || ln -s $(readlink -f $f) $D/assets/$b; done; cp -r $R/assets/textures $D/assets/; cp -r $R/shaders $R/tools $D/; cp $R/build/morningside $D/build/; cp $R/poses_mine.json $D/; echo $D
