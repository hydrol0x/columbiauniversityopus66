from stublib import *
from form0 import *
import sys,time,json
z=np.load('lion_q.npz'); Q,n=z['Q'],z['n']
g=Q[:,2]>1.215; Q,n=Q[g],n[g]
k=np.floor(Q/.055).astype(int); u,ix=np.unique(k,axis=0,return_index=True); Q,n=Q[ix],n[ix]; print(len(Q))
m=(Q[:,0]>.02)&(Q[:,1]>-.25)&(Q[:,1]<.75)&(Q[:,2]>1.82); Mx=Q[m]*[-1,1,1]+[-.01,0,0]; Mn=n[m]*[-1,1,1]
far=np.array([np.min(np.linalg.norm(Q-p,axis=1))>.07 for p in Mx]); Q=np.r_[Q,Mx[far]]; n=np.r_[n,Mn[far]]; print('with mirror',len(Q))
D=[0,.05,-.04]; PP=np.concatenate([Q+d*n for d in D]); T=np.repeat(D,len(Q)); W=np.repeat([1,.5,.5],len(Q)); NQ=len(Q)
x0=np.array(flat(F0)) if len(sys.argv)<3 else np.load(sys.argv[2]); xr=x0.copy()
def ev(x,P=PP): G=PF(P); form(G,unflat(F0,x)); return G.f.astype(float)
def res(x): r=ev(x)-T; r[NQ:2*NQ]=np.minimum(r[NQ:2*NQ],0); r[2*NQ:]=np.maximum(r[2*NQ:],0); return r*W
cost=lambda r,x:(np.log1p((r/.04)**2)).sum()*.0016+.4*((x-xr)**2).sum()
x=x0.copy(); lam=1e-2; t0=time.time(); r=res(x); print('start',np.abs(r[:NQ]).mean())
for it in range(int(sys.argv[1])):
    J=np.zeros((len(r),len(x)),np.float32)
    for i in range(len(x)): y=x.copy(); y[i]+=.004; J[:,i]=(res(y)-r)/.004
    w=1/(1+(r/.04)**2); H=J.T@(w[:,None]*J)+np.eye(len(x))*.4; b=J.T@(w*r)+.4*(x-xr)
    for _ in range(5):
        d=np.clip(-np.linalg.solve(H+lam*np.diag(np.diag(H)),b),-.05,.05); y=x+d; r2=res(y)
        if cost(r2,y)<cost(r,x): x,r=y,r2; lam=max(lam*.4,1e-4); break
        lam*=4
    print(it,round(time.time()-t0,1),'mean abs',np.abs(r[:NQ]).mean().round(4),'p90',np.percentile(np.abs(r[:NQ]),90).round(3),flush=True)
np.save('form_x.npy',x); np.savez('fit_res.npz',Q=Q,r=ev(x,Q)); F=unflat(F0,x); json.dump(F,open('form.json','w'))
