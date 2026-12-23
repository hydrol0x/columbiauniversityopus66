# lz.py x0 y0 x1 y1 step: our ground minus the lidar's (raw), cm; letters for the surface
import sys,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad8c2b06a2be114b3/tools')
import campus_layout as C, shapely
from shapely.geometry import Point
D='/tmp/claude-0/s/948675706019/scratchpad/upground/'
a=np.load(D+'up.npy')[:,:3]; b=np.load('/tmp/claude-0/s/948675706019/scratchpad/furnald/gnd.npy'); a=np.vstack([a,b]).astype(float)
x0,y0,x1,y1,s=map(float,sys.argv[1:6]); S=[q for q in C.S if q[2].intersects(shapely.box(x0,y0,x1,y1))]
for q in S: shapely.prepare(q[2])
print('       '+' '.join('%5.0f'%x for x in np.arange(x0+s/2,x1,s)))
for y in np.arange(y1-s,y0-1e-6,-s):
    r=[]
    for x in np.arange(x0,x1,s):
        cx,cy=x+s/2,y+s/2; hit=[q for q in S if q[2].contains(Point(cx,cy))]
        k=(abs(a[:,0]-cx)<s*.45)&(abs(a[:,1]-cy)<s*.45)
        if not hit or k.sum()<3: r.append('  .  '); continue
        z=C.ZF[hit[-1][1]](cx,cy); l=np.percentile(a[k,2],30); d=(z-l)*100
        r.append('%3.0f%-2s'%(d,hit[-1][0][:2]) if abs(d)<150 else '  xx ')
    print('%6.1f '%(y+s/2)+' '.join(r))
