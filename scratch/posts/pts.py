import sys,laspy,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools');from frame import *
S='/tmp/claude-0/s/948675706019/scratchpad/'; O=[]; seen=set(); import glob,os
for f in sorted(glob.glob(S+'riverside/laz/*.laz')+glob.glob(S+'uppercampus/laz/*.laz')):
    if os.path.basename(f) in seen: continue
    seen.add(os.path.basename(f))
    with laspy.open(f) as l:
        h=l.header; cx,cy=sp2loc(np.array([h.mins[0],h.maxs[0],h.mins[0],h.maxs[0]]),np.array([h.mins[1],h.mins[1],h.maxs[1],h.maxs[1]]))
        if cx.max()<-118 or cx.min()>150 or cy.max()<-285 or cy.min()>200: continue
        n=0
        for c in l.chunk_iterator(2000000):
            x,y=sp2loc(np.asarray(c.x),np.asarray(c.y));m=(x>-118)&(x<150)&(y>-285)&(y<200)
            if not m.any(): continue
            z=np.asarray(c.z)[m]*FT; n+=m.sum()
            O.append(np.stack([x[m],y[m],z,np.asarray(c.classification)[m],np.asarray(c.return_number)[m]*10+np.asarray(c.number_of_returns)[m],np.minimum(np.asarray(c.intensity)[m],65535)],1).astype(np.float32))
        print(os.path.basename(f),n)
A=np.concatenate(O);np.save(S+'posts/pts.npy',A);print(A.shape,A.min(0),A.max(0))
