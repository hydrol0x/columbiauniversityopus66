import sys,json,numpy as np
from ba import raw,proj
from scipy.optimize import least_squares
def fit(X,uv,c0,fr=(0,1,2,3,4,5,6),fs=5,pri=None):
    fr=list(fr); X=np.array(X,float); uv=np.array([raw(*q) for q in uv])
    def r(x):
        c=np.array(c0,float); c[fr]=x; e=[]
        for p,q in zip(X,uv): e+=list(proj(c,p)-q)
        if pri: e+=pri(c)
        return e
    s=least_squares(r,np.array(c0,float)[fr],loss='soft_l1',f_scale=fs,x_scale='jac'); c=np.array(c0,float); c[fr]=s.x; R=np.array([proj(c,p)-q for p,q in zip(X,uv)]); return c,R
if __name__=='__main__':
    P=np.load('x3.npy')
    T='''785,300 1002,621
843,488 1234,1139
783,160 1083,239
783,197 1083,362
828,194 1221,352
783,234 1074,461
781,360 1051,800
781,441 1045,1000
672,361 783,766
683,152 825,196
706,152 890,190
1146,436 2105,1035
1118,386 2003,888
936,338 1470,734
848,392 1240,870'''
    X=[];uv=[]
    for l in T.split('\n'):
        a,b=l.split(); u,v=map(int,a.split(',')); X.append(P[v,u]); uv.append(tuple(map(float,b.split(','))))
    print(np.round(X,2).tolist())
    c,R=fit(X,uv,[141,-98,44.6,113,8,39,0]); print(c.round(2)); print(np.c_[R.round(0)].tolist())
