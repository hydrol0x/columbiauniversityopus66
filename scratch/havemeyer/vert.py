import numpy as np
from fit2 import *
p=np.load('cam2.npy'); P=pts(p); A,B=cams(p)
def dep(c,n): return proj(c,*P[n])[1]
for c,nm,L in ((A,'A',{'base':(2736,2725,2752),'j1':(1500,1770,2086)}),):
    d=[dep(c,n) for n in ('SE','NE','SW')]; print(nm,'depth',d,'f',c[3])
    M=[];y=[]
    for i,(k,v) in enumerate(L.items()):
        for dd,vv in zip(d,v): r=[1,0,0]; r[1+i]=-c[3]/dd; M.append(r); y.append(vv)
    s,r,_,_=np.linalg.lstsq(np.array(M),np.array(y),rcond=None); print('v0',s[0],'z-zc',s[1:],'height',s[2]-s[1],'res',np.array(M)@s-y)
    # sensitivity: f independent check
