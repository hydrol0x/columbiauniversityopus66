#!/bin/bash
# both.sh : scenes before (old shaders and textures) and after
T=/tmp/claude-0/s/948675706019/scratchpad/texmetal; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa087758f8f864a23
export TEX=${TEX:-1024} FR=${FR:-4} SZ=${SZ:-480} 
[ -e $T/old/assets/models ] || for a in bake models ui world; do ln -s $(readlink -f $W/assets/$a) $T/old/assets/$a; done
if [ -n "$BEFORE" ]; then REPO=$T/old python3 $T/set1.py $T/b_models.jpg alma,lion,jeff,cand,urn,lampp,fencec,bench,trash 2>&1 | tail -3; LAYERS=M_COPPER,M_SLATE,M_CONCRETE,M_PAINT REPO=$T/old python3 $T/set2.py $T/b_flat.jpg roofn,rooff,roofd,slaten,slatef,slategr,sash,bar,tar 2>&1 | tail -3; fi
REPO=$W python3 $T/set1.py $T/a_models.jpg alma,lion,jeff,cand,urn,lampp,fencec,bench,trash 2>&1 | tail -3; LAYERS=M_COPPER,M_SLATE,M_CONCRETE,M_PAINT REPO=$W python3 $T/set2.py $T/a_flat.jpg roofn,rooff,roofd,slaten,slatef,slategr,sash,bar,tar 2>&1 | tail -3
