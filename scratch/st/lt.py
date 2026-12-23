import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools/blender'); sys.argv=['x','--','/tmp/x']
import b_statues as b, numpy as np
G=b.lion_volume(.0085); G.f=b.redist(G.f,G.h); P,Q=G.shell(); a=P[Q[:,2]]-P[Q[:,0]]; c=P[Q[:,3]]-P[Q[:,1]]; ar=np.linalg.norm(np.cross(a,c),axis=1)/2; y=P[Q[:,0]]
print('INFO raw tris',len(Q)*2,'area head',ar[y[:,1]<-.6].sum(),'body',ar[(y[:,1]>0)].sum(), 'P range',P.min(0),P.max(0))
S=G.normal(P,.0085); 
