import re
s=open('c109.py').read().split("if __name__")
from fit import *
for cx in (105,115,122,130):
    pts=[((445,370),(161.6,-422.5,56.9)),((1505,375),(161.6,-438.1,56.9)),((975,45),(160.6,-430.3,62.7)),((390,165),(164.2,-421.1,62.9)),((1560,170),(164.2,-439.5,62.9))]
    U=np.array([p[0] for p in pts],float);X=np.array([p[1] for p in pts],float)
    C=Cam.__new__(Cam);C.W,C.H=1920,1440
    r=least_squares(lambda q:(C.proj(X,np.array([cx,q[0],q[1],q[2],q[3],q[4],q[5]]))-U).ravel().tolist()+[(q[1]-39.8)*15],[-430,39.5,1.57,.3,0,2000],x_scale=[10,3,.1,.1,.05,300])
    q=r.x; C.q=np.array([cx,q[0],q[1],q[2],q[3],q[4],q[5]]); print(cx,round(r.cost,1),np.round(C.q,2).tolist(),np.round(C.proj(X)-U,0).tolist())
    exec("if 1:"+s[1].split(":",1)[1].replace("\\n","\n")) if cx in(115,122) else None
