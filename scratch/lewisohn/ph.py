import numpy as np, math
from scipy.optimize import least_squares
from cam import basis
n=float('nan')
# params: x y z yaw pitch roll f v0
U0=2048.
def proj(P,p):
    q=(np.atleast_2d(np.array(P,float))-p[:3])@basis(p[3],p[4],p[5]).T
    return np.stack([q[:,0]/q[:,2]*p[6]+U0,q[:,1]/q[:,2]*p[6]+p[7]],1),q[:,2]
ED=[ # x y u v
 (-117.52,-16.92,3021,1640),(-117.52,-16.92,3020,1860),(-99.95,-16.94,2816.5,1640),(-99.95,-16.94,2815,1780),(-117.57,-61.36,3619,1640),(-117.57,-61.36,3617.6,1840),
 (-117.36,17.81,2454,1600),(-117.36,17.81,2453,1890),(-117.35,63.35,1529,1560),(-117.35,63.35,1529,1880),(-100.2,63.35,1447.5,1600),(-100.2,63.35,1447,1880),(-117.76,74.01,1286,1700),(-117.76,74.01,1285,1880),
 ]
PT=[(-86.53,.47,79.5,2435,n,1),(-99.65,.42,63.19,2559,n,1),(-118.0,-61.4,40.58,n,2003,1),(-118.0,-16.9,40.9,n,2005.5,1),(-118.,20.,41.26,n,2017,1),(-118.,60.,41.7,n,2039,1)]
def zat(x,y,v,p):
    lo,hi=0,150
    for _ in range(45):
        m=(lo+hi)/2
        if proj((x,y,m),p)[0][0,1]>v: lo=m
        else: hi=m
    return (lo+hi)/2
def res(p,full=False):
    r=[]
    for x,y,u,v in ED: r.append(proj((x,y,zat(x,y,v,p)),p)[0][0,0]-u)
    for x,y,z,u,v,w in PT:
        q=proj((x,y,z),p)[0][0]
        if u==u: r.append((q[0]-u)*w)
        if v==v: r.append((q[1]-v)*w)
    if full: return np.array(r)
    r+= [p[5]*3, (p[4])*0.5,(p[7]-1635)*.002]
    return np.array(r)
def solve(p0): s=least_squares(res,p0,loss='soft_l1',f_scale=2.,x_scale=[10,10,5,5,2,1,300,100]);return s.x,s.cost
if __name__=='__main__':
    best=None
    for x0,y0,f in ((-220,20,4000),(-247,95,3100)):
        yaw=0
        p,c=solve([x0,y0,58,-3,0,0,f,1635]); print(np.round(p,2),round(c,2))
        if abs(p[3])<90: best=(p,c)
    p=best[0]; np.save('ph.npy',p); print(np.round(res(p,True),1))
def onx(u,v,x,p):
    r=np.array([(u-U0)/p[6],(v-p[7])/p[6],1.])@basis(p[3],p[4],p[5]); t=(x-p[0])/r[0]; q=p[:3]+r*t; return round(q[1],2),round(q[2],2)
def ony(u,v,y,p):
    r=np.array([(u-U0)/p[6],(v-p[7])/p[6],1.])@basis(p[3],p[4],p[5]); t=(y-p[1])/r[1]; q=p[:3]+r*t; return round(q[0],2),round(q[2],2)
