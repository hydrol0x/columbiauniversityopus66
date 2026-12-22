# fit camera and unknown wall levels from one still. solve(cam0, frame, V, L, fixz, anchors, sig)
import sys,math,numpy as np
from scipy.optimize import least_squares
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa82c58ea578d56d0/tools')
import video_match as v
v.W,v.H=3840,2160
def solve(cam0,fr,V,L,fixz={},known={},sig=(.5,.5,.25,3,3,.8,1.5),z0=55,xz=None):
    # fr: ox,oy,yaw of the facade. V: (x,out,[(u,v),..]) points on vertical edges. L: name:(out,[(u,v)...]). fixz: name:z (hard-ish), known: name:(guess,sigma)
    ox,oy,yaw=fr; c,s=math.cos(yaw),math.sin(yaw); names=list(L)
    def W(x,o,z): x,o,z=map(np.asarray,(x,o,z)); y=-o; return np.stack([ox+x*c-y*s,oy+x*s+y*c,z],-1)
    c0=np.array(cam0,float)
    def ray(cam,uv,o):    # point of the plane out=o under the pixels: x,z
        uv=np.asarray(uv,float); a=v.unproject(uv,np.ones(len(uv)),cam); C=np.array(cam[:3]); d=a-C; n=np.array([s,-c]); den=d[:,:2]@n; t=(o-((C[:2]-[ox,oy])@n))/den; P=C+d*t[:,None]; q=P[:,:2]-[ox,oy]; return q@np.array([c,s]),P[:,2],np.linalg.norm(P-C,axis=1),v.focal(cam[5])
    def res(p):
        cam=c0+p[:7]*np.array(sig); r=list(p[:7]*.7)
        for x,o,uv in V: X,Z,D,f=ray(cam,uv,o); r+=list((X-x)*f/D/1.5)
        for k,n in enumerate(names):
            o,uv=L[n]; X,Z,D,f=ray(cam,uv,o); r+=list((Z-p[7+k])*f/D/1.5)
            if n in fixz: r.append((p[7+k]-fixz[n])/.02)
            if n in known: r.append((p[7+k]-known[n][0])/known[n][1])
        return np.array(r)
    p=np.r_[np.zeros(7),[fixz.get(n,known.get(n,(z0,))[0]) for n in names]]; R=least_squares(res,p,loss='soft_l1',x_scale='jac'); p=R.x; cam=c0+p[:7]*np.array(sig); J=np.linalg.pinv(R.jac.T@R.jac); sd=np.sqrt(np.diag(J))
    print('cam',np.round(cam,3).tolist(),'cost',round(R.cost,2),'n',len(R.fun))
    for k,n in enumerate(names): o,uv=L[n]; X,Z,_,_=ray(cam,uv,o); print(f'{n:8} z {p[7+k]:.3f} +-{sd[7+k]:.3f}  spread',np.round(Z-p[7+k],2).tolist())
    for x,o,uv in V: X,Z,_,_=ray(cam,uv,o); print(f'  x {x:7.2f} seen',np.round(X,2).tolist())
    return cam,dict(zip(names,p[7:])),lambda uv,o:[np.round(q,2) for q in ray(cam,uv,o)[:2]]
