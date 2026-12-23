from sv import *
from scipy.optimize import least_squares
F.size(2000,1125)
Pn=np.array(P,float); U=np.array(uv,float)
ph=lambda x,y:(420+x/2,y/2)
# off the plane: E wall column at 179.38, ledges; bridge upper right end
ex=[((XE,179.38,Z0+GH*5),ph(1755,155)),((XE,179.38,Z0+GH*4),ph(1757,352)),((-101.42,138.73,73.80),ph(203,418)),((-101.42,138.73,69.42),ph(203,583)),((-101.42,138.73,63.0),ph(203,832)),((-101.42,138.73,58.72),ph(205,1000))]
Pn=np.vstack([Pn,[a for a,_ in ex]]); U=np.vstack([U,[b for _,b in ex]])
for zc in (47.8,48.4,49.0):
  for fov in (0,45.7):
    def res(c):
        c=np.array(c); 
        if fov: c[5]=fov
        q,z=v.project(Pn,c); r=(q-U); r[z<.3]=500; return np.append(r.ravel(),(c[2]-zc)*40)
    b=None
    for y0 in (110,130,150):
        s=least_squares(res,[-40,y0,zc,160,12,50,0],loss='soft_l1',f_scale=3,x_scale=[10,10,5,5,5,5,2],max_nfev=500)
        if b is None or s.cost<b.cost: b=s
    r=res(b.x)[:-1].reshape(-1,2); n=np.hypot(*r.T); print(zc,fov,np.round(b.x,2),'rms',round(float(np.sqrt((n**2).mean())),2),np.round(n[-6:],1))
