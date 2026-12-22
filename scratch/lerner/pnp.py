# hand-picked camera solving: points (P,uv) and lines (A,B,uv) in undistorted 1280x720 pixels
import sys,json,math; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/lerner')
import numpy as np
from scipy.optimize import least_squares
F=720/2/math.tan(math.radians(55.5)/2)
def basis(yaw,pitch,roll):
    a,b,r=(math.radians(q) for q in (yaw,pitch,roll)); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(f,u0); s/=np.linalg.norm(s); return np.stack([s,-np.cross(s,f),f])
def proj(P,c): q=(np.atleast_2d(P)-c[:3])@basis(*c[3:6]).T; return q[:,:2]/np.maximum(q[:,2:],1e-3)*F+[640,360]
def solve(g,pts,lines,zg=None,wz=20.,verbose=True,fix=None):
    P=np.array([p for p,_ in pts],float).reshape(-1,3); uv=np.array([q for _,q in pts],float).reshape(-1,2)
    def res(c):
        r=[]
        if len(P): r+=list((proj(P,c)-uv).ravel())
        for A,B,q in lines:
            a,b=proj([A,B],c); d=b-a; n=np.array([-d[1],d[0]])/np.linalg.norm(d); r.append(float(np.dot(np.array(q)-a,n)))
        r=list(np.arctan(np.array(r)/12)*12)
        r.append(c[5]*1); 
        if zg is not None: r.append((c[2]-zg-1.6)*wz)
        return r
    best=None
    for dy in (-6,0,6):
        for dx in (-4,0,4):
            g0=np.array(g,float); g0[0]+=dx; g0[1]+=dy; s=least_squares(res,g0,x_scale=[1,1,.3,1,1,1]); 
            if best is None or s.cost<best.cost: best=s
    c=best.x
    if verbose:
        r=res(c); print('cam',np.round(c,2),'resid',np.round(r,1))
    return c
def ray(uv,c): d=np.array([(uv[0]-640)/F,(uv[1]-360)/F,1.])@basis(*c[3:6]); return d/np.linalg.norm(d)
def on(uv,c,axis,val): d=ray(uv,c); t=(val-c[axis])/d[axis]; return c[:3]+d*t
def onplane(uv,c,p0,n): d=ray(uv,c); n=np.array(n,float); t=np.dot(np.array(p0)-c[:3],n)/np.dot(d,n); return c[:3]+d*t
def V(x,y): return (x,y,30.),(x,y,80.)
PF='/tmp/claude-0/s/948675706019/scratchpad/lerner/cams.json'
def save(sec,c):
    try: K=json.load(open(PF))
    except Exception: K={}
    K[str(sec)]=[float(v) for v in c]; json.dump(K,open(PF,'w'))
def load(sec): return np.array(json.load(open(PF))[str(sec)])
