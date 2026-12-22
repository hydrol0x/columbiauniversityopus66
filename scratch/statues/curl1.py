import sys; sys.argv=['x','fc']
import simjob as J, numpy as np, json
P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/poses_pool.json')); C=J.cams(J.S+'fc_sfm/0'); D={}
for s,q in P.items():
    n=int((int(s)+1)*29.97)
    if n in C: D[n]=q
print({n:round(n/29.97-1) for n in D}); p=J.from_poses('fc',D); print('scale',p['s'])
def rep(p):
    for n,q in D.items(): R,c=J.world(p,*C[n]); e=np.degrees(np.arccos(np.clip((np.trace(R@J.v.basis(q[3],q[4],q[6]).T)-1)/2,-1,1))); print(n,round(n/29.97-1),'pos',np.round(c-np.array(q[:3]),2),'rot %.2f'%e)
rep(p)
from itertools import combinations
np.savez('fc_sim.npz',s=p['s'],R=p['R'],t=p['t'])
