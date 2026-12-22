import sys,laspy,numpy as np,collections
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools');from frame import *
O=[]
for n in ['992232','990232','992235','992230','995235','990230']:
    with laspy.open(f'laz/{n}.laz') as l:
        for c in l.chunk_iterator(3000000):
            X,Y=np.asarray(c.x),np.asarray(c.y);x,y=sp2loc(X,Y);m=(x>-665)&(x<-275)&(y>-725)&(y<725)
            if not m.any(): continue
            O.append(np.stack([x[m],y[m],np.asarray(c.z)[m]*FT,np.asarray(c.classification)[m],np.asarray(c.return_number)[m]*10+np.asarray(c.number_of_returns)[m],np.minimum(np.asarray(c.intensity)[m],65535)],1).astype(np.float32))
    print(n,sum(len(o) for o in O),flush=True)
A=np.concatenate(O);np.save('raw/pts.npy',A);print(A.shape,A.min(0),A.max(0),collections.Counter(A[:,3].astype(int).tolist()))
