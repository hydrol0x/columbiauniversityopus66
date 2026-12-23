import sys,laspy,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools');from frame import *
O=[]
for n in ['riverside/laz/992232.laz','riverside/laz/992230.laz','uppercampus/laz/995232.laz']:
    with laspy.open(n) as l:
        k=0
        for c in l.chunk_iterator(3000000):
            X,Y=np.asarray(c.x),np.asarray(c.y);x,y=sp2loc(X,Y);m=(x>-128)&(x<-40)&(y>-205)&(y<-118)
            if not m.any(): continue
            k+=m.sum(); O.append(np.stack([x[m],y[m],np.asarray(c.z)[m]*FT,np.asarray(c.classification)[m],np.asarray(c.return_number)[m]*10+np.asarray(c.number_of_returns)[m],np.minimum(np.asarray(c.intensity)[m],65535)],1).astype(np.float32))
        print(n,k)
A=np.concatenate(O);np.save('furnald/pts.npy',A);print(A.shape)
