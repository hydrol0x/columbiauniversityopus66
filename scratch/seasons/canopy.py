import sys,numpy as np,laspy
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-ae0b6a7369368ad07/tools')
from frame import sp2loc,FT
O=[]
for f in sys.argv[1:]:
    n=0; cl={}
    with laspy.open(f) as l:
        for c in l.chunk_iterator(2000000):
            x,y=sp2loc(np.asarray(c.x),np.asarray(c.y)); z=np.asarray(c.z)*FT; k=(x>-190)&(x<190)&(y>-330)&(y<330)&(z<100)&(z>25)
            if not k.any(): continue
            q=np.asarray(c.classification)[k]; 
            for a,b in zip(*np.unique(q,return_counts=True)): cl[int(a)]=cl.get(int(a),0)+int(b)
            O.append(np.stack([x[k],y[k],z[k],np.asarray(c.return_number)[k]*10.+np.asarray(c.number_of_returns)[k],q,np.asarray(c.intensity)[k]],1).astype(np.float32))
    print(f,cl,flush=True)
P=np.concatenate(O); print(P.shape,P.min(0),P.max(0)); np.save(S+'seasons/canopy.npy',P)
