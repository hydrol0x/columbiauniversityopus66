#!/bin/bash
# snap.sh NAME : freeze binary, shaders and textures of the worktree in texmetal/snap/NAME
S=/tmp/claude-0/s/948675706019/scratchpad; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa087758f8f864a23; D=$S/texmetal/snap/$1; rm -rf $D; mkdir -p $D/build $D/assets; cp $W/build/morningside $D/build/; cp -r $W/shaders $W/tools $W/src $D/; cp -r $W/assets/textures $D/assets/; for a in bake models ui world; do ln -s $(readlink -f $W/assets/$a) $D/assets/$a; done; echo $D
