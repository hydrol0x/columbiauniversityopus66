cd /tmp/claude-0/s/948675706019/scratchpad/hartley2
[ -f icp4.log ] && exit 0
python3 - <<'P'
import json
a=json.load(open('ch.json')); t=json.load(open('t2.json')); t.pop('23616',0)
for k,v in t.items(): a[k]=v
json.dump(a,open('ci.json','w')); print(sorted(a,key=int))
P
timeout 1200 python3 icp.py ci.json t4.json -w 18 1388 1390 1392 1400 1404 1406 1408 1410 1412 1430 1432 1434 1436 1438 1440 1450 1452 1454 > icp4.log 2>&1
