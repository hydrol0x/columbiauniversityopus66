S=/tmp/claude-0/s/948675706019/scratchpad; H=$S/hartley2; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a9896617d2dd455f8; . $S/env.sh; cd $W; ls -la $H/bin_f; mkdir -p $H/lant
ONLY=ha_lantern,ha_dial timeout 300 blender -b --python tools/blender/b_hartley.py -- assets/models --shot $H/lant 2>&1 | tail -4
export POSES=$H/pf.json ENG=$H/bin_f NOBAKE=1 WORK=$S; cd $H; timeout 900 python3 rendx.py 512 6 $H/rf_ 1402 1448 1526 1524 1504 1446 1380
[ -f extra.sh ] && bash extra.sh
