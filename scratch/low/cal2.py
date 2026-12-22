import numpy as np
from scipy.optimize import least_squares
import cal
from cal import c,z1,z2,z3
P=[q for q in cal.P]
G=[(0,-61.5,43.15,None,3015,1.5),(-10,-49.2,46.52,None,2822,1.5),(-10,-32.6,50.35,None,2672,1.5)]
names=['cx','cy','f','d','xc','zc','yaw','s','c','top','oct']
def model(p,X,Y,Z):
    cx,cy,f,d,xc,zc,yaw,ps,pc,pt,po=p; dy=Y-(-30.1-d); Z={'s':ps,'c':pc,67.46:pt,77.11:po}.get(Z,Z)
    x=(X if X is not None else 0)-xc; ca,sa=np.cos(yaw),np.sin(yaw); xr=x*ca-dy*sa; yr=x*sa+dy*ca
    return cx+f*xr/yr, cy-f*((Z if Z is not None else 0)-zc)/yr
def res(p):
    r=[]
    for X,Y,Z,u,v,w in P+G:
        U,V=model(p,X,Y,Z)
        if u is not None: r.append((U-u)*w)
        if v is not None: r.append((V-v)*w)
    r+=[(p[5]-43.4)*8,(p[9]-67.42)*30,(p[10]-77.15)*30]
    return r
s=least_squares(res,[2500,2938,4285,80.8,0,45.2,0,63,60,67.4,77],x_scale=[100,100,100,1,1,1,.01,1,1,1,1])
p=s.x; Zoff=0
def inv(u,v,Y): return cal.inv(u,v,Y,p)
if __name__=='__main__':
    print(dict(zip(names,np.round(p,3))), 'cam y',-30.1-p[3])
    for q in P+G: U,V=model(p,*q[:3]); print(q[:3],q[3] and round(U-q[3],1),q[4] and round(V-q[4],1))
