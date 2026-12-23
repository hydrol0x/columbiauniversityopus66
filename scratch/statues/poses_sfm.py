import json,sys,numpy as np
from simjob import cams,topose,world,S
P='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/poses_mine.json'; d=json.load(open(P))
for clip in sys.argv[1:]:
    z=np.load(S+clip+'_sim.npz'); p=dict(s=float(z['s']),R=z['R'],t=z['t']); C=cams(S+clip+'_sfm/0')
    for s in range(300,1200):
        n=int((s+1)*29.97); n=min(C,key=lambda k:abs(k-n)) if min(abs(k-n) for k in C)<=0 else None
        if n: R,c=world(p,*C[n]); d[str(s)]=[round(float(q),4) for q in topose(R,c)]; print(s,n,d[str(s)])
json.dump(d,open(P,'w'))
