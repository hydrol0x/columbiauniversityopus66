S=/tmp/claude-0/s/948675706019/scratchpad; H=$S/hartley2; . $S/env.sh; cd $H; export POSES=$H/pf.json NOBAKE=1 WORK=$S
L="1336 1360 1380 1396 1402 1428 1444 1446 1448 1504 1510 1524 1526 1528 1576"
ENG=$H/bin_g python3 rendx.py 1024 12 $H/rg_ 1402 1448 1526 1524 1504 1446 1380 1528 "ph:overcast:157.6757,-299.4280,36.8142,104.0207,-12.6508,72.0569,-3.2764"
ENG=$H/bin_first2 python3 video_matchx.py rank $H/rankc $L > rankc2.log 2>&1
ENG=$H/bin_g python3 video_matchx.py rank $H/ranke $L > ranke.log 2>&1
