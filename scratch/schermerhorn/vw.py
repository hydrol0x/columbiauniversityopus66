import sys,json,numpy as np,cv2; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
from scipy.optimize import least_squares
S='/tmp/claude-0/s/948675706019/scratchpad'; P=json.load(open(S+'/poses_pool.json')); F=v.focal(55.5)
def pr(c,X):
    q=(np.atleast_2d(np.asarray(X,float))-np.asarray(c[:3]))@v.basis(c[3],c[4],c[6]).T; n=q[:,:2]/q[:,2:3]; r2=(n**2).sum(1,keepdims=True); m=n*(1+v.K1*r2+v.K2*r2*r2); m[q[:,2]<=0]=1e4; return m*F+[320,180]
def ray(c,u,w):
    d=np.array([(u-320)/F,(w-180)/F]); q=d.copy()
    for _ in range(12): r2=(q**2).sum(); q=d/(1+v.K1*r2+v.K2*r2*r2)
    return np.array(c[:3]),np.array([q[0],q[1],1])@v.basis(c[3],c[4],c[6])
def on(c,u,w,ax,pl): o,d=ray(c,u,w); i='xyz'.index(ax); return (o+d*(pl-o[i])/d[i]).round(2)
def solve(pts,inits,show=True):
    X=np.array([a for a,_ in pts],float); U=np.array([b for _,b in pts],float); best=None
    f=lambda q: (pr([*q[:5],55.5,q[5]],X)-U).clip(-300,300).ravel()
    for i in inits:
        r=least_squares(f,i,x_scale=[1,1,1,3,3,3],loss='soft_l1',f_scale=2)
        if best is None or r.cost<best.cost: best=r
    c=[*best.x[:5],55.5,best.x[5]]; e=(pr(c,X)-U)
    if show: print('cam',np.round(c,2).tolist()); print('err',e.round(1).tolist())
    return c
def ortho(t,c,ax,pl,a0,a1,z0,z1,k,out,flip=False,step=1):
    im=cv2.imread(S+'/all/f_%04d.jpg'%(t//2+1)); W=int((a1-a0)*k);H=int((z1-z0)*k); a=np.linspace(a0,a1,W); z=np.linspace(z1,z0,H); A,Z=np.meshgrid(a,z); L=np.full(A.size,pl)
    X=np.stack([A.ravel(),L,Z.ravel()],1) if ax=='y' else np.stack([L,A.ravel(),Z.ravel()],1); m=pr(c,X).reshape(H,W,2).astype(np.float32); r=cv2.remap(im,m[...,0],m[...,1],cv2.INTER_CUBIC,borderValue=(60,60,60))
    if flip: r=r[:,::-1].copy()
    for t_ in np.arange(np.ceil(a0/step)*step,a1,step): x=int((t_-a0)*k); x=W-1-x if flip else x; cv2.line(r,(x,0),(x,H),(255,160,80),1); cv2.putText(r,f'{t_:g}',(x+2,10),0,.35,(0,255,255),1)
    for t_ in np.arange(np.ceil(z0/step)*step,z1,step): y=int((z1-t_)*k); cv2.line(r,(0,y),(W,y),(255,160,80),1); cv2.putText(r,f'{t_:g}',(2,y-2),0,.35,(0,255,255),1)
    cv2.imwrite(out,r)
def solve2(pts,cons,inits,k=12.):
    """pts: (X,Y,Z),(u,v); cons: (u,v),axis,plane,coord,value  -> coordinate of the hit on the plane"""
    X=np.array([a for a,_ in pts],float).reshape(-1,3); U=np.array([b for _,b in pts],float).reshape(-1,2)
    def f(q):
        c=[*q[:5],55.5,q[5]]; r=list((pr(c,X)-U).clip(-300,300).ravel()) if len(pts) else []
        for (u,w),ax,pl,co,val in cons:
            o,d=ray(c,u,w); i='xyz'.index(ax); t=(pl-o[i])/d[i]; j='xyz'.index(co); r.append(np.clip((o[j]+d[j]*t-val)*k,-200,200) if t>0 else 200)
        return np.array(r)
    best=None
    for i in inits:
        r=least_squares(f,i,x_scale=[1,1,.3,3,3,3],loss='soft_l1',f_scale=2)
        if best is None or r.cost<best.cost: best=r
    c=[*best.x[:5],55.5,best.x[5]]; print('cam',np.round(c,2).tolist(),'cost',round(best.cost,1)); print((f(best.x)).round(1).tolist()); return c
