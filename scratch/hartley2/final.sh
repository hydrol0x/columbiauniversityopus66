S=/tmp/claude-0/s/948675706019/scratchpad; H=$S/hartley2; cd $H
timeout 900 python3 chain.py ch.json '1394>1393' '1393>1392' '1392>1391' '1391>1390' '1390>1389' '1389>1388' '1398>1399' '1399>1400' '1400>1401' '1402>1403' '1403>1404' '1404>1405' '1405>1406' '1406>1407' '1407>1408' '1408>1410' '1410>1412' '1412>1414' '1414>1416' '1428>1429' '1429>1430' '1430>1431' '1431>1432' '1432>1433' '1433>1434' '1434>1435' '1435>1436' '1436>1438' '1438>1440' '1448>1449' '1449>1450' '1450>1451' '1451>1452' '1452>1453' '1453>1454' '1454>1455' '1455>1456' '1456>1458' '1458>1460' > ch.log 2>&1
. $S/env.sh; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a9896617d2dd455f8; export POSES=$H/pf.json ENG=$H/bin_first NOBAKE=1; [ -x $ENG ] || ENG=$H/morningside_before
timeout 900 python3 $H/video_matchx.py rank $H/rankb 1336 1360 1380 1396 1402 1428 1444 1446 1448 1504 1510 1524 1526 1528 1576 > $H/rankb.log 2>&1
export ENG=$H/bin_c NOBAKE=1
timeout 900 python3 $H/video_matchx.py rank $H/ranka 1336 1360 1380 1396 1402 1428 1444 1446 1448 1504 1510 1524 1526 1528 1576 > $H/ranka.log 2>&1
cd $H; [ -f extra.sh ] && bash extra.sh
