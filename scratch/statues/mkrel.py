import numpy as np
z=np.load('lion_q.npz'); Q=z['Q'].astype(float); Q=Q[Q[:,2]>1.205]; c=.014; k=np.floor(Q/c).astype(int); u,inv=np.unique(k,axis=0,return_inverse=True); inv=inv.ravel(); n=np.bincount(inv); P=np.stack([np.bincount(inv,Q[:,i])/n for i in range(3)],1); P=P[n>1]; P[:,2]+=.12
o=np.lexsort((P[:,0],P[:,1],P[:,2])); p=np.round(P[o]*1000).astype(np.int16); d=np.diff(p,axis=0,prepend=np.zeros((1,3),np.int16)); import os
D='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools/blender/relief'; os.makedirs(D,exist_ok=True); np.savez_compressed(D+'/lion.npz',d=d); print(len(p),os.path.getsize(D+'/lion.npz'))
