import math,numpy as np
from scipy.optimize import least_squares
W,H=640,360; FOV,K1,K2=55.5,-.08,.01
def basis(yaw,pitch,roll):
    a,b,r=(math.radians(q) for q in (yaw,pitch,roll)); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(f,u0); s/=np.linalg.norm(s); return np.stack([s,-np.cross(s,f),f])
def proj(P,c,fov=FOV):
    q=(P-np.array(c[:3]))@basis(c[3],c[4],c[5]).T; z=q[:,2]; xy=q[:,:2]/z[:,None]; r2=(xy**2).sum(1,keepdims=True); xy=xy*(1+K1*r2+K2*r2*r2); f=H/2/math.tan(math.radians(fov)/2); return xy*f+[W/2,H/2]
X0,X1,Y0,Y1=-117.36,-100.20,17.81,63.35
def face(k,s,z,out=0):
    """s along the side (seen from outside, from its left end), z above the first floor, out: metres in front of the pavilion wall"""
    return {'W':(X0-out,Y1-s,z),'E':(X1+out,Y0+s,z),'S':(X0+s,Y0-out,z),'N':(X1-s,Y1+out,z)}[k]
def solve(pts,g,fov=FOV):
    P=np.array([face(*p[0]) for p in pts],float); uv=np.array([p[1] for p in pts],float)
    r=least_squares(lambda c:(proj(P,c,fov)-uv).ravel(),g,loss='soft_l1',f_scale=1.5,x_scale=[1,1,1,1,1,1]); e=np.hypot(*(proj(P,r.x,fov)-uv).T); return r.x,e
