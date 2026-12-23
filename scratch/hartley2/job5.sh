S=/tmp/claude-0/s/948675706019/scratchpad; H=$S/hartley2; . $S/env.sh; cd $H; export POSES=$H/pool.json NOBAKE=1 WORK=$S
L="1336 1360 1380 1396 1402 1428 1444 1446 1448 1504 1510 1524 1526 1528 1576"
ENG=$H/bin_first2 python3 video_matchx.py rank $H/rankp1 $L > rankp1.log 2>&1
ENG=$H/bin_g python3 video_matchx.py rank $H/rankp2 $L > rankp2.log 2>&1
