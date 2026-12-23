import numpy as np,math
from scipy.optimize import least_squares
SW=(55.64,73.98);SE1=(72.53,73.98);NW=(55.66,98.49);SW2=(101.21,73.75);SE2=(118.2,73.73)
def B(a,b,r):
    f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(f,u); s/=np.linalg.norm(s); return np.stack([s,-np.cross(s,f),f])
# params: x y z yaw pitch roll f cx cy | zs
def pj(p,X): q=(np.atleast_2d(np.asarray(X,float))-p[:3])@B(p[3],p[4],p[5]).T; return q[:,:2]/q[:,2:]*p[6]+[p[7],p[8]]
class Cam:
    def __init__(s,P,size,p0,nz,zfix,vert=()):
        s.P,s.V,s.size=P,vert,size; s.zf=zfix
        def res(p,full=False):
            z=list(zfix)+list(p[9:]); r=[]
            for (X,Y),k,u,v in P: q=pj(p,[X,Y,z[k]])[0]; r.append((q[0]-u,q[1]-v))
            for (X,Y),Z,u,v in s.V: q=pj(p,[X,Y,Z])[0]; r.append((q[0]-u,0)) 
            r=np.array(r); return r if full else np.r_[r.ravel(),(p[7]-size[0]/2)/60,(p[8]-size[1]/2)/400,p[5]*200]
        s.res=res; best=None
        for q0 in p0:
            q=least_squares(res,q0,loss='soft_l1',f_scale=2,x_scale=[1,1,1,.05,.05,.05,100,50,50]+[.1]*nz)
            if best is None or q.cost<best.cost: best=q
        s.p=best.x; s.cost=best.cost
    def ray(s,u,v):
        p=s.p; d=np.array([(u-p[7])/p[6],(v-p[8])/p[6],1.])@B(p[3],p[4],p[5]); return p[:3],d
    def onY(s,u,v,Y): o,d=s.ray(u,v); t=(Y-o[1])/d[1]; r=o+d*t; return np.array([r[0],r[2]])
    def onX(s,u,v,X): o,d=s.ray(u,v); t=(X-o[0])/d[0]; r=o+d*t; return np.array([r[1],r[2]])
