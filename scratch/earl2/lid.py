import sys,laspy,numpy as np,glob,os
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools');from frame import *
S='/tmp/claude-0/s/948675706019/scratchpad/'; O=[];seen=set()
for n in sorted(glob.glob(S+'*/laz/*.laz')):
    b=os.path.basename(n)
    if b in seen: continue
    seen.add(b)
    with laspy.open(n) as l:
        h=l.header; cx=[];
        c=[sp2loc(np.array([X]),np.array([Y])) for X in (h.mins[0],h.maxs[0]) for Y in (h.mins[1],h.maxs[1])]; c=np.array(c)[:,:,0]
        if c[:,0].min()>-55 or c[:,0].max()<-125 or c[:,1].min()>40 or c[:,1].max()<-40: continue
        k=0
        for c in l.chunk_iterator(3000000):
            x,y=sp2loc(np.asarray(c.x),np.asarray(c.y));m=(x>-125)&(x<-50)&(y>-40)&(y<40)
            if not m.any(): continue
            k+=m.sum(); O.append(np.stack([x[m],y[m],np.asarray(c.z)[m]*FT,np.asarray(c.classification)[m],np.asarray(c.return_number)[m],np.asarray(c.intensity)[m]],1).astype(np.float32))
        print(b,k)
A=np.concatenate(O);np.save(S+'earl2_private/pts.npy',A);print(A.shape)
