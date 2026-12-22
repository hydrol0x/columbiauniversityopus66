"""camera from clicked points: solve(points [(X,Y,Z,u,v)], start, free) -> cam [x y z yaw pitch fov roll k1 k2]; pixels of the 3840x2160 picture (or any W,H)"""
import numpy as np, math, json, os
from scipy.optimize import least_squares
S='/tmp/claude-0/s/948675706019/scratchpad/westside/'; OC=S+'ocams.json'
def basis(yaw,pitch,roll):
    a,b,r=(math.radians(q) for q in (yaw,pitch,roll)); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(f,u0); s/=np.linalg.norm(s); return np.stack([s,-np.cross(s,f),f])
def proj(P,c,W=3840,H=2160):
    f=H/2/math.tan(math.radians(c[5])/2); q=(np.atleast_2d(P)-np.array(c[:3]))@basis(c[3],c[4],c[6]).T; z=q[:,2]; xy=q[:,:2]/np.maximum(z,1e-3)[:,None]; r2=(xy**2).sum(-1,keepdims=True); k1=c[7] if len(c)>7 else 0; k2=c[8] if len(c)>8 else 0
    return xy*(1+k1*r2+k2*r2*r2)*f+[W/2,H/2],z
def solve(pts,start,free='xyzhpr',W=3840,H=2160,prior=None,eye=None,loss=4.):
    pts=np.array(pts,float); P,uv=pts[:,:3],pts[:,3:5]; idx=[ 'xyzhpfrkq'.index(c) for c in free]; c0=np.array(list(start)+[0.]*(9-len(start)),float)
    sc=np.array([1,1,1,1,1,1,1,.05,.05])
    def full(t): c=c0.copy(); c[idx]=c0[idx]+t*sc[idx]; return c
    def res(t):
        c=full(t); a,z=proj(P,c,W,H); r=(a-uv).ravel(); r[np.repeat(z<.3,2)]=2000; ex=[]
        if eye is not None: ex.append((c[2]-eye)*60)
        if 'r' in free: ex.append(c[6]*1.5)
        return np.concatenate([r,ex])
    s=least_squares(res,np.zeros(len(idx)),loss='soft_l1',f_scale=loss*W/3840*2,x_scale='jac',max_nfev=400); c=full(s.x); a,z=proj(P,c,W,H); return c,a-uv
def save(key,c): D=json.load(open(OC)) if os.path.exists(OC) else {}; D[key]=[round(float(v),4) for v in c]; json.dump(D,open(OC,'w'),indent=0)
def load(key): return np.array(json.load(open(OC))[key])
