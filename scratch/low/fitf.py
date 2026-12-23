import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/low'); import pnp; from pnp import vm,S; import numpy as np
from scipy.optimize import least_squares
def D(xy,k1,k2): r2=(xy**2).sum(-1,keepdims=True); return xy*(1+k1*r2+k2*r2*r2)
f0=vm.focal(55.5)
for s in ('254','264','216'):
    g,P=S[s]; P=np.array(P,float); X=P[:,:3]; u=P[:,3:]/2.5; raw=vm.distort((u-[320,180])/f0,vm.K1)*f0   # back to the raw frame
    for mode in ('fixed','fov','fov+k','fov+k, Y,Z stretch'):
        def pr(p):
            fov=p[6] if mode!='fixed' else 55.5; k=(p[7],0) if 'k' in mode else (vm.K1,vm.K2); Q=X.copy()
            q=(Q-p[:3])@vm.basis(p[3],p[4],p[5]).T; xy=D(q[:,:2]/q[:,2:],*k); return xy*vm.focal(fov)
        r=least_squares(lambda p:(pr(p)-(raw)).ravel(),[*g,55.5,-.08],loss='soft_l1'); e=np.linalg.norm(pr(r.x)-(raw),axis=1); print(s,mode,np.round(r.x,2),'mean %.2f max %.2f'%(e.mean(),e.max()))
print('principal point free')
for s in ('254','264','216'):
    g,P=S[s]; P=np.array(P,float); X=P[:,:3]; u=P[:,3:]/2.5; raw=vm.distort((u-[320,180])/f0,vm.K1)*f0
    def pr(p): q=(X-p[:3])@vm.basis(p[3],p[4],p[5]).T; xy=D(q[:,:2]/q[:,2:],vm.K1,vm.K2); return xy*vm.focal(p[6])+[0,p[7]*10]
    for fx in (0,1):
        r=least_squares(lambda p:np.r_[(pr(p)-raw).ravel(),(p[6]-55.5)*(0 if fx else 100)],[*g,55.5,0],loss='soft_l1'); e=np.linalg.norm(pr(r.x)-raw,axis=1); print(s,fx,np.round(r.x,2),'mean %.2f max %.2f'%(e.mean(),e.max()))
