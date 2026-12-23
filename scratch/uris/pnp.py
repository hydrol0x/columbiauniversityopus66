# carry a solved pose to neighbouring frames through the two facade planes of Uris
import sys,json,cv2,numpy as np
from scipy.optimize import least_squares
from orth import v,R,pose
def feat(sec):
    f=cv2.imread(f'../all/f_{sec//2+1:04d}.jpg'); g=cv2.createCLAHE(2.,(8,8)).apply(cv2.cvtColor(cv2.resize(f,(1280,720),interpolation=cv2.INTER_CUBIC),6)); return cv2.SIFT_create(8000,contrastThreshold=.008).detectAndCompute(g,None)
def rayw(cam,uv):
    f=v.focal(v.FOV); d=(uv-[320,180])/f; q=d.copy()
    for _ in range(15): r2=(q**2).sum(1,keepdims=True); q=d/(1+v.K1*r2+v.K2*r2*r2)
    r=np.c_[q,np.ones(len(q))]@v.basis(cam[3],cam[4],cam[6]); return r
def plane(cam,uv):
    r=rayw(cam,uv); o=np.array(cam[:3]); P=np.full((len(uv),3),np.nan)
    for y,x0,x1,z0,z1 in ((84.7,-24.8,25,62.3,85.6),(69.5,-24.6,24.6,47.7,62.1)):
        t=(y-o[1])/r[:,1]; q=o+r*t[:,None]; m=(t>0)&(q[:,0]>x0)&(q[:,0]<x1)&(q[:,2]>z0)&(q[:,2]<z1); P[m]=q[m]
    return P
def carry(src,dst,guess):
    c=pose(src); a,da=feat(src); b,db=feat(dst); m=[p for p,q in cv2.BFMatcher().knnMatch(da,db,k=2) if p.distance<.8*q.distance]
    ua=np.array([a[p.queryIdx].pt for p in m])/2; ub=np.array([b[p.trainIdx].pt for p in m])/2; P=plane(c,ua); ok=~np.isnan(P[:,0]); P,ub=P[ok],ub[ok]
    def res(q,full=False):
        cam=[*q[:5],55.5,q[5]]; p,z=v.project(P,cam,v.K1); e=np.linalg.norm(p-ub,axis=1); return e if full else np.r_[(p-ub).ravel(),(q[2]-48.05)*20,q[5]*.5]
    best=None
    for g in guess:
        s=least_squares(res,[*g[:5],0.],loss='cauchy',f_scale=1.5); e=res(s.x,True); n=(e<2).sum()
        if best is None or n>best[0]: best=(n,s.x,len(e),np.median(e[e<4]) if (e<4).any() else 99)
    n,q,N,med=best; print(src,'->',dst,n,'of',N,'med',round(float(med),2),np.round(q,2)); 
    if n>25: J=json.load(open(R+'/poses_mine.json')); J[str(dst)]=[round(float(t),3) for t in [*q[:5],55.5,q[5]]]; json.dump(J,open(R+'/poses_mine.json','w'),indent=0)
if __name__=='__main__':
    carry(380,382,[(8,40,48,120,12),(6,40,48,115,12),(9,40.3,48,130,8)]); carry(372,376,[(18,40,48,140,6),(15,40,48,150,5)]); carry(372,374,[(20,40,48,140,6)]); carry(380,378,[(13,40,48,110,12),(14,40,48,120,12)]); carry(372,370,[(23,38,48,110,8),(24,36,48,90,10)])
    carry(372,352,[(30,25,47.7,117,15)]); carry(372,350,[(32,22,47.7,117,15)]); carry(352,348,[(34,20,48,117,12)])
