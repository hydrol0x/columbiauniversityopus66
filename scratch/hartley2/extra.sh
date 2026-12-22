cd /tmp/claude-0/s/948675706019/scratchpad/hartley2
[ -f icp5.log ] && exit 0
python3 - <<'P'
import json
a=json.load(open('ch.json')); t=json.load(open('t2.json')); t.pop('23616',0)
for k,v in t.items(): a[k]=v
json.dump(a,open('ci.json','w')); print(sorted(a,key=int))
P
timeout 1200 python3 icp.py ci.json t4.json -w 18 1388 1390 1392 1399 1400 1401 1427 1449 1450 > icp5.log 2>&1
. ../env.sh; export POSES=$PWD/pf.json ENG=$PWD/bin_first NOBAKE=1
timeout 900 python3 video_matchx.py rank $PWD/rankc 1336 1360 1380 1396 1402 1428 1444 1446 1448 1504 1510 1524 1526 1528 1576 > rankc.log 2>&1
export ENG=$PWD/bin_f
timeout 900 python3 video_matchx.py rank $PWD/rankd 1336 1360 1380 1396 1402 1428 1444 1446 1448 1504 1510 1524 1526 1528 1576 > rankd.log 2>&1
