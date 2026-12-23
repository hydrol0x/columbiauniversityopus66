import numpy as np
Q=np.load('lp.npy'); x,y,z=Q[:,0],Q[:,1],Q[:,2]
from scipy.optimize import least_squares
def fit(name,xc,ys,z0,z1,Rs=(.45,.5,.55)):
    s=(abs(x-xc)<1.0)&(z>z0)&(z<z1)&(y>ys[0])&(y<ys[1]); px,py=x[s],y[s]
    if len(px)<5: print(name,xc,'few',len(px)); return
    for R in Rs:
        sgn=-1 if name=='N' else 1
        r=least_squares(lambda p: np.hypot(px-p[0],py-p[1])-R,[xc,(ys[0]+ys[1])/2+sgn*.3],loss='soft_l1',f_scale=.03); d=np.hypot(px-r.x[0],py-r.x[1])-R
        print(name,xc,'R',R,'c',np.round(r.x,3),'rms',round(float(np.median(abs(d))),3),len(px))
for xc in (-97.9,-93.4,-89,-83.8,-79.3,-74.7): fit('N',xc,(-120.75,-119.95),48.4,56.4)
for xc in (-93.2,-88.6,-84.3,-79.7): fit('S',xc,(-138.95,-138.0),48.4,57)
