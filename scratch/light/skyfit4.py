# NOT YET RUN. How the seen sky must change under the new camera: gains, contrast and saturation per hour, against the film's skies.  python3 skyfit.py d2
from pfit import *
LIGHT=[(1000,0),(1080,.36),(1200,.84),(1320,.56),(1440,.38),(1700,.30),(1920,.45),(2160,.45),(2280,.84),(2400,.9)]
D=sys.argv[1]; p=S+'pf_%s.npz'%D
X=build(D) if not os.path.exists(p) else dict(np.load(p)); np.savez(p,**X)
k=X['sky']; Y={q:v[k] for q,v in X.items()}; dk=np.interp(Y['s'],*zip(*LIGHT)); Pn=dict(P0,expo_d=-.55,expo_e=-.69,a=1.02,k=3.5e-4,sat=.82,vig=.45,g1=.07,g2=.016,g3=.003,dr=.96,db=1.16,er=.945,eb=1.24)
NODE=np.array([0,.3,.55,.9]); h0=Y['h'].copy(); gl=Y['g'].copy()
T_=np.array([0,.3,.55,.9]); K_=np.array([[1,1,1],[.37,.53,.86],[.053,.72,1.62],[.036,.56,.94]]); kl=np.stack([np.exp(np.interp(dk,T_,np.log(K_[:,c]))) for c in range(3)],1)@Lw*2.5
def tr(x):
    G=np.exp(x[:12].reshape(4,3)); g=np.stack([np.exp(np.interp(dk,NODE,np.log(G[:,c]))) for c in range(3)],1); l=np.maximum(h0@Lw,1e-4); y=np.log(l/kl)-x[14]; q=np.where(y<0,x[12],x[13]); c=l[:,None]+(h0-l[:,None])*x[15]; return np.maximum(c,l[:,None]*.03)*np.exp(q*y)[:,None]*g
U=lab(Y['u'][None].astype(np.float32))[0]; grp=[np.nonzero(Y['s']==t)[0] for t in np.unique(Y['s'])]; grp=[g for g in grp if len(g)>90 and Y['s'][g[0]]>=1030]
FX=float(sys.argv[2]); L3_=np.array([1,1.3,1.3])
QQ=np.r_[.1,.3,.5,.7,.9]
UQ=[np.quantile(U[g],QQ,0) for g in grp]; WT=[1. if 60<q[2,0]<94 else .25 for q in UQ]
def LAB(x): c=tr(x); Z2=dict(Y,h=c); return labf(shade(Z2,dict(Pn,hd=FX)))
def res(x):
    L=LAB(x); r=np.concatenate([((np.quantile(L[g],QQ,0)-q)*L3_).ravel()*w for g,q,w in zip(grp,UQ,WT)]); return np.concatenate([r,x[:12]*4,x[12:14]*4,x[14:15]*4,(x[15:16]-1)*10])
x0=np.r_[np.zeros(12)+.03,.03,-.1,.05,1]; n=len(grp)*15
r=least_squares(res,x0,bounds=(np.r_[-2*np.ones(12),-.6,-.8,-1,.2],np.r_[2*np.ones(12),.6,.6,1,1.8]),diff_step=.03,x_scale=np.r_[np.ones(12)*.3,.2,.2,.3,.3],loss='soft_l1',f_scale=6)
rm=lambda v:(np.abs(v[:n]).mean()); print('unclipped frames',sum(w==1 for w in WT),'before',round(rm(res(np.r_[np.zeros(15),1])),2),'after',round(rm(res(r.x)),2)); print('gain',np.exp(r.x[3:12]).reshape(3,3).round(2).tolist(),'contrast lo hi pivot',r.x[12:15].round(3),'sat eve',r.x[15].round(3))
A,B2=LAB(np.r_[np.zeros(15),1]),LAB(r.x)
for t,k in(('unclipped',1.),('clipped',.25)): f=lambda L:np.mean([np.quantile(L[g],[.1,.5,.9],0) for g,w in zip(grp,WT) if w==k],0).round().astype(int).tolist(); print(t,'film',np.mean([q[[0,2,4]] for q,w in zip(UQ,WT) if w==k],0).round().astype(int).tolist(),'as is',f(A),'fit',f(B2))
