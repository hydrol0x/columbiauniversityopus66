# cameras of my own from clicked points (4K pixels). store: poses/<film>.poses.json
import json,math,sys,os,numpy as np
from scipy.optimize import least_squares
W='/tmp/claude-0/s/948675706019/scratchpad/law4k/'; LENS=json.load(open(W+'../refvid/lens.json')); LENS.setdefault('oct23',[None,0,0])
def basis(yaw,pitch,roll):
    a,b,r=(math.radians(q) for q in (yaw,pitch,roll)); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(f,u0); s/=np.linalg.norm(s); return np.stack([s,-np.cross(s,f),f])
def foc(fov): return 1080/math.tan(math.radians(fov)/2)
def proj(P,c,k1=0,k2=0):      # raw film pixel with lens
    q=(np.atleast_2d(np.array(P,float))-c[:3])@basis(c[3],c[4],c[6]).T; xy=q[:,:2]/q[:,2:3]; r2=(xy**2).sum(1,keepdims=True); xy=xy*(1+k1*r2+k2*r2*r2); return xy*foc(c[5])+[1920,1080],q[:,2]
def ray(film,c,u,v):
    l=LENS[film]; d=np.array([(u-1920)/foc(c[5]),(v-1080)/foc(c[5])]); q=d.copy()
    for _ in range(12): r2=(q**2).sum(); q=d/(1+l[1]*r2+l[2]*r2*r2)
    r=np.array([q[0],q[1],1])@basis(c[3],c[4],c[6]); return np.array(c[:3]),r/np.linalg.norm(r)
def solve(film,pts,c0,free_fov=True,fovs=.5,ws=None,prior=None):
    l=LENS[film]; P=np.array([p[:3] for p in pts],float); U=np.array([p[3:5] for p in pts],float); w=np.array([p[5] if len(p)>5 else 1 for p in pts])[:,None]
    def res(c):
        u,z=proj(P,c,l[1],l[2]); r=((u-U)*w).ravel(); r=np.where(np.repeat(z,2)<.3,1e4,r); e=[(c[5]-c0[5])/(fovs if free_fov else 1e-4)*3, c[6]/2]
        if prior: e+=[(c[i]-c0[i])/prior[i] for i in range(3)]
        return np.concatenate([r,e])
    b=least_squares(res,c0,loss='soft_l1',f_scale=6,x_scale=[1,1,1,1,1,1,1]); u,_=proj(P,b.x,l[1],l[2]); return b.x,np.round(u-U,1)
def load(film):
    p=W+f'poses/{film}.poses.json'; q=json.load(open(W+f'../refvid/{film}.poses.json')) if os.path.exists(W+f'../refvid/{film}.poses.json') else {}
    if os.path.exists(p): q.update(json.load(open(p)))
    return q
def save(film,s,c):
    os.makedirs(W+'poses',exist_ok=True); p=W+f'poses/{film}.poses.json'; q=json.load(open(p)) if os.path.exists(p) else {}; q[str(s)]=[round(float(v),3) for v in c]; json.dump(q,open(p,'w'))
def cam(view): f,s=view.split(':'); return load(f)[s]
def meet(*a):      # ('drone1:256',u,v) ...
    A=np.zeros((3,3)); b=np.zeros(3); R=[ray(v.split(':')[0],cam(v),u,w) for v,u,w in a]
    for p,d in R: Q=np.eye(3)-np.outer(d,d); A+=Q; b+=Q@p
    X=np.linalg.solve(A,b); return np.round(X,2),[round(float(np.linalg.norm(np.cross(X-p,d))),2) for p,d in R]
def on(view,u,v,ax,val): p,d=ray(view.split(':')[0],cam(view),u,v); i='xyz'.index(ax); return np.round(p+d*(val-p[i])/d[i],2)
def px(view,X): f=view.split(':')[0]; l=LENS[f]; return np.round(proj(X,cam(view),l[1],l[2])[0],1)
