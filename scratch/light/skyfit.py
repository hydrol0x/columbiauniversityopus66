# NOT YET RUN. How the seen sky must change under the new camera: gains, contrast and saturation per hour, against the film's skies.  python3 skyfit.py d2
from pfit import *
LIGHT=[(1000,0),(1080,.36),(1200,.84),(1320,.56),(1440,.38),(1700,.30),(1920,.45),(2160,.45),(2280,.84),(2400,.9)]
D=sys.argv[1]; p=S+'pf_%s.npz'%D
X=build(D) if not os.path.exists(p) else dict(np.load(p)); np.savez(p,**X)
k=X['sky']; Y={q:v[k] for q,v in X.items()}; dk=np.interp(Y['s'],*zip(*LIGHT)); Pn=dict(P0,expo_d=-.52,expo_e=-.64,a=1.02,k=3.5e-4,sat=.82,vig=.45,g1=.03,g2=.008,g3=.01,dr=.96,db=1.16,er=.945,eb=1.24)
NODE=np.array([0,.3,.55,.9]); h0=Y['h'].copy(); gl=Y['g'].copy()
def tr(x):
    G=np.exp(x[:12].reshape(4,3)); g=np.stack([np.exp(np.interp(dk,NODE,np.log(G[:,c]))) for c in range(3)],1); q=np.interp(dk,[0,.3],x[12:14]); s=np.interp(dk,[0,.3],x[14:16])
    l=np.maximum(h0@Lw,1e-4)[:,None]; c=l+(h0-l)*s[:,None]; return np.maximum(c,l*.03)*(l/2.2)**q[:,None]*g
U=lab(Y['u'][None].astype(np.float32))[0]; grp=[np.nonzero((Y['s']>=a)&(Y['s']<b))[0] for a,b in((0,300),(300,660),(660,1020),(1020,1170),(1170,1260),(1260,1370),(1370,1640),(1640,1830),(1830,2021))]; grp=[g for g in grp if len(g)>300]
QQ=np.r_[.05,.15,.3,.5,.7,.85,.95]
def res(x):
    c=tr(x); Z2=dict(Y,h=c,g=gl*(np.maximum(c.mean(0),1e-3)/np.maximum(h0.mean(0),1e-3))); L=labf(shade(Z2,Pn)); r=[((np.quantile(L[g],QQ,0)-np.quantile(U[g],QQ,0))*[1,1.3,1.3]).ravel() for g in grp]
    return np.concatenate(r+[x[:12]*2.5,(x[12:14])*6,(x[14:16]-1)*6])
x0=np.r_[np.zeros(12),0,0,1,1]; r=least_squares(res,x0,bounds=(np.r_[-2*np.ones(12),-.6,-.6,.2,.2],np.r_[2*np.ones(12),.6,.6,1.3,1.3]),diff_step=.02,loss='soft_l1',f_scale=4)
print('gain per node',np.exp(r.x[:12]).reshape(4,3).round(3).tolist(),'contrast',r.x[12:14].round(3),'sat',r.x[14:].round(3))
