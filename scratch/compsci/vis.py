import sys,json,math,numpy as np
sys.argv=['x']; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-aec8cbed0a70f8ada/tools')
import film as F; v=F.v
F.size(3840,2160)
for f in ['tour','kid','feb21','drone1','drone2']:
    P=F.poses(f); F.lens(f); out=[]
    for s in sorted(P,key=int):
        c=P[s]; p=np.array([[108,153,53.5],[118,153,53.],[118,140,40],[90,160,50],[100,135,50]],float); uv,d=v.project(p,c); n=sum((d>1)&(uv[:,0]>0)&(uv[:,0]<3840)&(uv[:,1]>0)&(uv[:,1]<2160)); r=np.linalg.norm(p[0]-np.array(c[:3]))
        if n and r<260: out.append((s,int(n),int(r)))
    print(f,out)
