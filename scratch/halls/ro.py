import sys,json
import numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'
sys.argv=['x']; exec(open(S+'halls/pnp.py').read())
P=json.load(open(S+'refvid/tour.poses.json')); M=json.load(open(S+'halls/mypose.json'))
for k in ('1444','1400'): print(k,P[k],M.get(k))
ax=31.07
for nm,k,uvs in (('right1444','1444',((2625,605),(2770,605),(2518+100,430))),('mid1400','1400',((2110+310*1.203,450+(770-467)*1.203),(2110+385*1.203,450+(770-467)*1.203)))):
    for c in (P[k],M.get(k)):
        if c is None: continue
        c=np.array(c,float)
        for uv in uvs: p=on(c,'y',-244.35,uv); print(nm,round(117.23-p[0]-ax,2),round(p[2],2))
