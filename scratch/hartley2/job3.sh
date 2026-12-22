S=/tmp/claude-0/s/948675706019/scratchpad; H=$S/hartley2; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a9896617d2dd455f8; . $S/env.sh; cd $W; ls -la $H/bin_g
ONLY=ha_dial timeout 300 blender -b --python tools/blender/b_hartley.py -- assets/models --shot $H/lant 2>&1 | tail -2
export POSES=$H/pf.json NOBAKE=1 WORK=$S; cd $H
ENG=$H/bin_g timeout 900 python3 rendx.py 1024 8 $H/rg_ 1402 1448 1526 1524 1504 1446 1380 1528 "ph:overcast:157.6757,-299.4280,36.8142,104.0207,-12.6508,72.0569,-3.2764"
timeout 900 env ENG=$H/bin_g python3 video_matchx.py rank $H/ranke 1336 1360 1380 1396 1402 1428 1444 1446 1448 1504 1510 1524 1526 1528 1576 > ranke.log 2>&1
