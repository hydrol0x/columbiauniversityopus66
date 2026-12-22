import numpy as np
from scipy.optimize import minimize, differential_evolution
g=np.load('/tmp/claude-0/s/948675706019/scratchpad/furnald/gnd.npy')
q=g[(abs(g[:,0]+.4)<4.5)&(g[:,1]>-125)&(g[:,1]<-114)]
u=q[np.hypot(q[:,0]+.4,q[:,1]+120.6)<3.6]
import sys
def sig(t): return 1/(1+np.exp(-np.clip(t,-30,30)))
def model(p,x,y):
    cx,cy,r1,r2,z1,z2,s=p; r=np.hypot(x-cx,y-cy)
    return r,z1,z2,s
def f(p):
    cx,cy,r1,r2,z1,z2,z3,s=p; r=np.hypot(u[:,0]-cx,u[:,1]-cy); m=(u[:,1]>cy-1.4)|(r<r2-.2)
    z=z3+(z2-z3)*sig((r2-r)/s)+(z1-z2)*sig((r1-r)/s); e=abs(z-u[:,2])[m]; return np.minimum(e,.25).mean()
R=differential_evolution(f,[(-1.2,.6),(-121.4,-120),(.9,1.6),(1.6,2.6),(42.3,42.5),(41.5,41.9),(41,41.5),(.03,.3)],seed=1,maxiter=400,tol=1e-8)
print(R.x.round(3),R.fun)
n=q[(q[:,1]>-119)]; 
for y0 in np.arange(-125,-114,.5):
    m=(q[:,1]>=y0)&(q[:,1]<y0+.5)&(abs(q[:,0]+.4)>2.9); print(round(y0,1),q[m][:,2].mean().round(2),m.sum(), end=' | ')
print()
m=(q[:,1]<-122)&(abs(q[:,0]+.4)<2.8)
o=np.argsort(q[m][:,1])
print(q[m][o].round(2).tolist())
