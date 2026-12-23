import numpy as np, cv2, sys
from scipy.optimize import least_squares
fo=1080/np.tan(np.radians(55.5/2))
R=[(54.48,2068,470),(53.96,2072,555),(53.44,2075,650),(52.92,2080,757),(52.40,2085,870),(51.88,2090,985),(51.36,2092,1105),(50.84,2096,1228)]
L=[(54.48,1165,275),(53.96,1145,365),(53.44,1115,468),(52.92,1083,580),(52.40,1047,697),(51.88,1005,818)]
def cam(p): return cv2.Rodrigues(np.array(p[3:6]))[0], np.array(p[:3])
def pr(p,X): r,c=cam(p); q=(np.atleast_2d(X)-c)@r.T; return np.c_[1920+p[7]*q[:,0]/q[:,2],1080+p[7]*q[:,1]/q[:,2]]
JO=[(51.36,3172,1250),(50.84,3215,1376),(50.32,3258,1508),(49.80,3298,1645),(49.28,3340,1795),(48.76,3385,1955),(48.24,3432,2120)]
JI=[(51.36,3075,1240),(50.84,3110,1365),(50.32,3147,1498),(49.80,3183,1635),(49.28,3222,1785),(48.76,3265,1945),(48.24,3303,2110)]
CE=[(2,1,2475,450),(2,1,2555,830),(2,1,2640,1250),(2,1,2745,1800),(2,-1,2155,200),(2,-1,2175,800),(2,-1,2210,1200),(2,-1,2245,1960),(1,1,3350,440),(1,1,3460,655),(1,1,3700,1150),(1,-1,3050,450),(1,-1,3180,840),(1,-1,3300,1240),(1,-1,3590,2060)]
def cyl(p,c,s,z):
    xc={2:2.51,1:6.42}[c]+p[11]; yc=p[10]; r=.64-(z-49)*.004*1.5; C=p[:2]; d=np.array([xc,yc])-C; D=np.hypot(*d); a=np.arcsin(r/D); t=np.arctan2(d[1],d[0])-s*a; L=np.sqrt(D*D-r*r); return [C[0]+L*np.cos(t),C[1]+L*np.sin(t),z]
def zof(p,c,s,u,v):
    lo,hi=44.,75.
    for _ in range(30):
        m=(lo+hi)/2; q=pr(p,cyl(p,c,s,m))[0]
        if q[1]>v: lo=m
        else: hi=m
    return m
def res(p):
    X=[(p[6],0,z) for z,_,_ in R]+[(-p[6],0,z) for z,_,_ in L]+[(p[8],0,z) for z,_,_ in JO]+[(p[9],0,z) for z,_,_ in JI]; U=[(u,v) for _,u,v in R+L+JO+JI]; ce=[(pr(p,cyl(p,c,t,zof(p,c,t,u,v)))[0][0]-u)*.7 for c,t,u,v in CE]+[(p[11])/.03,(p[10]+.91)/.05]; return np.r_[(pr(p,X)-np.array(U)).ravel(),ce,(p[7]-fo)/20]
# looking toward -y'... frame: x right as seen, y into the wall (+), z up; camera at y<0
def start():
    el=np.radians(30); f=np.array([0,np.cos(el),np.sin(el)]); rt=np.array([1,0,0]); dn=-np.cross(rt,f); dn=np.cross(f,rt); return cv2.Rodrigues(np.stack([rt,dn,f]))[0].ravel()
import os
best=None
for x0 in ([] if os.path.exists("/tmp/claude-0/s/948675706019/scratchpad/plaza/pnp.npy") else (-1,0,1)):
    s=least_squares(res,np.r_[[x0,-6,47.6],start(),1.95,fo,5.78,5.2,-.91,0],x_scale=[1,1,1,.3,.3,.3,1,100,1,1,1,1],loss='soft_l1')
    if best is None or s.cost<best.cost: best=s
p=np.load("/tmp/claude-0/s/948675706019/scratchpad/plaza/pnp.npy")
def inv(u,v,y=0): r,c=cam(p); d=np.array([(u-1920)/p[7],(v-1080)/p[7],1])@r; t=(y-c[1])/d[1]; return c+d*t
if __name__=='__main__':
    for n,u,v in [('arch crown L of key',1562,528),('crown R',1700,555),('arch edge 53.96 joint',1800,605),('53.44',1888,668),('52.92',1955,742),('52.4',1972,855),('51.88',1985,972),('L 53.44?',1235,625),('L 52.92',1150,720),('L arch 1320',1318,555),('band top R',2062,385),('band top L',1200,205),('key foot L',1568,530),('key foot R',1685,555),('key top L',1570,372),('key top R',1700,398),('letter I top',1245,232),('letter I bottom',1240,272),('I end',1525,415),('win L',1435,240),('win R',1862,350)]: q=inv(u,v); print(n,np.round(q,3),'r from (0,52.45)',round(float(np.hypot(q[0],q[2]-52.45)),3))
