"""static + things pass times (ms) of the bench runs in cost.log, with and without weathering"""
import re,collections
R=collections.defaultdict(lambda: collections.defaultdict(list)); d=None
for l in open('/tmp/claude-0/s/948675706019/scratchpad/weather/cost.log'):
    m=re.match(r'== NOWEATHER=(\d)',l)
    if m: d=int(m[1]); head=0; continue
    if l.startswith('THOUSANDS'): head=1
    m=re.match(r"(.{14})\s*((?:[\d.]+\s+){12,}[\d.]*)$",l)
    if m and not head and d is not None:
        v=[float(x) for x in m[2].split()]; R[m[1].strip()][d].append(v)
for n,r in R.items():
    if 0 in r and 1 in r:
        a=[min(x[k] for x in r[1]) for k in (6,7)]; b=[min(x[k] for x in r[0]) for k in (6,7)]; print('%-14s static %.2f -> %.2f  things %.2f -> %.2f  diff %.2f'%(n,a[0],b[0],a[1],b[1],sum(b)-sum(a)))
