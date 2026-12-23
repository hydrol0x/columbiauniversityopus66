import sys,os,numpy as np,laspy
W=os.environ['W']; S=os.environ['S']; sys.path.insert(0,W+'/tools'); from frame import sp2loc,FT
O=[]
for f in (S+'/riverside/laz/992230.laz',S+'/riverside/laz/992232.laz',S+'/east/laz/995230.laz'):
    with laspy.open(f) as l:
        h=l.header; print(f,h.mins,h.maxs,sp2loc(np.array([h.mins[0],h.maxs[0]]),np.array([h.mins[1],h.maxs[1]])),flush=True)
        for c in l.chunk_iterator(3000000):
            x,y=sp2loc(np.asarray(c.x),np.asarray(c.y)); k=(x>-125)&(x<125)&(y>-94)&(y<-42)
            if k.any(): O.append(np.stack([x[k],y[k],np.asarray(c.z)[k]*FT,np.asarray(c.classification)[k],np.asarray(c.return_number)[k]],1).astype(np.float32))
P=np.concatenate(O); np.save(S+'/plaza/pts.npy',P); print(P.shape,P.min(0),P.max(0))
