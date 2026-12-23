from solve_fr import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
Xh,Yh=-54.72,73.93
O=[(12797,377.0,3.0,(Xh,Yh,63.0),1),(12797,378,216.5,(Xh,Yh,47.80),1),(12797,498,217,(Xh,98.64,47.8),1),(12797,490.8,81,(Xh,98.64,63.0),1),
   (12857,412.5,202.2,(Xh,Yh,47.8),1),(12857,549.7,201.7,(Xh,98.64,47.8),1),(12857,542.5,56.7,(Xh,98.64,63.0),1),
   (13036,157.2,133,(-86.5,.4,79.14),.7),(13096,301.2,146,(-86.5,.4,79.14),.7),(13156,313.8,126.5,(-86.5,.4,79.14),.7),(13216,410.7,97,(-86.5,.4,79.14),.7)]
t=np.load('fr_top.npz'); R0=t['R']      # sfm -> levelled rough world
def proj(n,x):
    R,c=C[n]; q=R@(x-c); p=q[:2]/q[2]; r2=(p**2).sum(); return p*(1+K1*r2+K2*r2*r2)*F+[320,180]
def T(p): return np.exp(p[0]),Ro.from_rotvec(p[1:4]).as_matrix()@R0,p[4:7]     # world = s*R*x+t
def res(p):
    s,R,tt=T(p); r=[]
    for n,u,v,X,w in O: r+=list(w*(proj(n,R.T@(np.array(X)-tt)/s)-[u,v]))
    return np.array(r)
if __name__=='__main__':
    c0=C[12797][1]; p=np.r_[np.log(1.3),0,0,0,np.array([-39,53,47.9])-1.3*R0@c0]
    q=least_squares(res,p,loss='soft_l1',f_scale=2.); r=res(q.x).reshape(-1,2); s,R,tt=T(q.x); print('scale',s,'cost',q.cost); print(np.round(r,1))
    tl=R@R0.T; print('tilt of levelled frame',np.round(np.degrees(Ro.from_matrix(tl).as_rotvec()),2))
    for n in (12797,12857,12917,12977,13036,13096,13156,13216,13276,13336,13396,13456):
        if n in C: print(n,round(n/29.97-1,1),np.round(s*R@C[n][1]+tt,2))
    np.savez('fr_sim.npz',s=s,R=R,t=tt)
    for sc in (.9,1.,1.1):
        w=6.; q2=least_squares(lambda p: np.r_[res(p),(p[0]-np.log(sc))*1000],q.x,loss='soft_l1',f_scale=2.); s,R,tt=T(q2.x); print(sc,round(q2.cost,1),np.round(res(q2.x).reshape(-1,2),1).tolist()); print([ (n,np.round(s*R@C[n][1]+tt,1).tolist()) for n in (12797,12917,13036,13216,13396)])
        if sc==1.: np.savez('fr_sim0.npz',s=s,R=R,t=tt)
