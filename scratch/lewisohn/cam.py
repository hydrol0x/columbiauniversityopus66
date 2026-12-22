import cv2,numpy as np,math,sys,json
W,H=640,360;FOV,K1,K2=55.5,-.08,.01
A='/tmp/claude-0/s/948675706019/scratchpad/all/'
def focal(f): return H/2/math.tan(math.radians(f)/2)
F0=focal(FOV)
def distort(xy,k): r2=(xy**2).sum(-1,keepdims=True); return xy*(1+k*r2+K2*r2*r2)
def undistort(img,s=1,grow=1.0):
    # output at scale s with the same focal*s ; grow enlarges field
    w,h=int(W*s*grow),int(H*s*grow);y,x=np.mgrid[0:h,0:w].astype(np.float32);p=np.stack([(x-w/2+.5)/(F0*s),(y-h/2+.5)/(F0*s)],-1);q=distort(p,K1)*F0
    return cv2.remap(img,(q[...,0]+W/2-.5).astype(np.float32),(q[...,1]+H/2-.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
def frame(sec): return cv2.imread(A+f'f_{int(sec)//2+1:04d}.jpg')
def basis(yaw,pitch,roll):
    a,b,r=(math.radians(q) for q in (yaw,pitch,roll));f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]);u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r);s=np.cross(f,u0);s/=np.linalg.norm(s);return np.stack([s,-np.cross(s,f),f])
def project(P,c): q=(np.atleast_2d(P)-np.array(c[:3]))@basis(c[3],c[4],c[6]).T; return q[:,:2]/q[:,2:]*focal(c[5])+[W/2,H/2]
def ray(u,v,c): return np.array([(u-W/2)/focal(c[5]),(v-H/2)/focal(c[5]),1.])@basis(c[3],c[4],c[6])
def onx(u,v,c,x): r=ray(u,v,c); t=(x-c[0])/r[0]; return np.array(c[:3])+r*t
def ony(u,v,c,y): r=ray(u,v,c); t=(y-c[1])/r[1]; return np.array(c[:3])+r*t
def solve(P,uv,c0,fixz=None,free=(0,1,2,3,4,6),prior={6:(0,3.)}):
    from scipy.optimize import least_squares
    P=np.array(P,float);uv=np.array(uv,float);c=np.array(c0,float)
    # uv may contain nan for free coordinate
    def f(x):
        d=c.copy();d[list(free)]=x;r=(project(P,d)-uv);r=np.where(np.isnan(r),0,r).ravel();e=[(d[i]-m)*w for i,(m,w) in prior.items()];return np.concatenate([r,e])
    s=least_squares(f,c[list(free)],loss='soft_l1',f_scale=2.);d=c.copy();d[list(free)]=s.x;r=project(P,d)-uv;return d,r
import struct
class Terr:
    def __init__(s):
        d=open('/home/user/columbiauniversityopus66/assets/world/terrain.bin','rb').read();p=0;s.g=[]
        for _ in range(2):
            x0,y0,st,w,h=struct.unpack_from('<fffii',d,p);p+=20;s.g.append((x0,y0,st,w,h,np.frombuffer(d,'<f4',w*h,p).reshape(h,w)));p+=4*w*h
    def __call__(s,x,y):
        for x0,y0,st,w,h,z in s.g:
            u=(x-x0)/st;v=(y-y0)/st
            if 0<=u<w-1 and 0<=v<h-1: i,j=int(u),int(v);a,b=u-i,v-j;return float((z[j,i]*(1-a)+z[j,i+1]*a)*(1-b)+(z[j+1,i]*(1-a)+z[j+1,i+1]*a)*b)
def zat(x,y,v,c):
    lo,hi=20.,120.
    for _ in range(40):
        m=(lo+hi)/2
        if project([(x,y,m)],c)[0][1]>v: lo=m
        else: hi=m
    return (lo+hi)/2
def solve2(edges,pts,c0,prior,it=12,verbose=True):
    """edges: (x,y,u,v) a pixel on the vertical edge above (x,y); pts: (x,y,z,u,v) nan allowed"""
    c=np.array(c0,float)
    for _ in range(it):
        P=[(x,y,zat(x,y,v,c)) for x,y,u,v in edges]+[p[:3] for p in pts]; uv=[(u,float('nan')) for x,y,u,v in edges]+[p[3:] for p in pts]
        c2,r=solve(P,uv,c,prior=prior); d=np.abs(c2-c).max(); c=c2
        if d<1e-3: break
    if verbose: print(np.round(c,2)); print(' '.join('%.1f'%x for x in r[:len(edges),0]),'|',np.round(r[len(edges):],1).tolist())
    return c
