# ba2.py OBSFILE [poses.json to write]: cameras + named dimensions, linear expressions as coordinates
import os; os.environ["OPENBLAS_NUM_THREADS"]=os.environ["OMP_NUM_THREADS"]="1"
import numpy as np, sys, json, math
from scipy.optimize import least_squares
W_,H_,FOV,K1,K2=640,360,float(os.environ.get('FOVV','55.5')),float(os.environ.get('K1V','-.08')),.01; F=H_/2/math.tan(math.radians(FOV)/2)
class L:
    def __init__(s,d=None,c=0.): s.d=dict(d or {}); s.c=float(c)
    def __add__(s,o): o=o if isinstance(o,L) else L(c=o); d=dict(s.d); [d.__setitem__(k,d.get(k,0)+v) for k,v in o.d.items()]; return L(d,s.c+o.c)
    __radd__=__add__
    def __mul__(s,k): return L({a:b*k for a,b in s.d.items()},s.c*k)
    __rmul__=__mul__
    def __neg__(s): return s*-1
    def __sub__(s,o): return s+(-o if isinstance(o,L) else -float(o))
    def __rsub__(s,o): return -s+o
CAM={};INIT={};PRIOR={};OBS=[]
class NS(dict):
    def __missing__(s,k):
        import builtins
        if hasattr(builtins,k): return getattr(builtins,k)
        if k in INIT: return L({k:1.})
        raise NameError(k)
def par(name,v,s=None): INIT[name]=v; (PRIOR.__setitem__(name,(v,s)) if s else None); ns[name]=L({name:1.})
def ob(s,k,x0,y0,l):          # l: (X,Y,x,y,z[,weight]) in zoomed pixels
    for o in l:
        w=o[5] if len(o)>5 else 1.; OBS.append((s,x0+o[0]/k,y0+o[1]/k,*o[2:5],w))
_auto=[0]
def free(v,s=30.): _auto[0]+=1; n='_%d'%_auto[0]; par(n,v,s); return L({n:1.})
def win(s,k,x0,y0,X,yc,w,z0,z1,TL=None,TR=None,BR=None,BL=None,wt=1.,sg=1):      # window seen from the west: left = north (larger y). sg=-1 mirrored
    for q,a,z in ((TL,.5,z1),(TR,-.5,z1),(BR,-.5,z0),(BL,.5,z0)):
        if q: OBS.append((s,x0+q[0]/k,y0+q[1]/k,X,yc+w*(a*sg),z,wt))
ns=dict(CAM=CAM,INIT=INIT,PRIOR=PRIOR,OBS=OBS,par=par,ob=ob,free=free,win=win,L=L,np=np)
exec(compile(open(sys.argv[1]).read(),sys.argv[1],'exec'),ns)
cs=sorted(CAM); nc=len(cs); names=list(INIT); ix={n:i for i,n in enumerate(names)}; N=len(OBS)
A=np.zeros((N,3,len(names))); B=np.zeros((N,3))
for i,o in enumerate(OBS):
    for k in range(3):
        q=o[3+k]
        if isinstance(q,L): B[i,k]=q.c; [A.__setitem__((i,k,ix[n]),v) for n,v in q.d.items()]
        else: B[i,k]=q
ci=np.array([cs.index(o[0]) for o in OBS]); uv=np.array([[o[1],o[2]] for o in OBS],float); wt=np.array([o[6] for o in OBS],float)[:,None]
def bas(c):
    a,b,r=np.radians(c[:,3]),np.radians(c[:,4]),np.radians(c[:,5]); f=np.stack([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)],1); u0=np.stack([np.sin(a)*np.sin(r),-np.cos(a)*np.sin(r),np.cos(r)],1); s=np.cross(f,u0); s/=np.linalg.norm(s,axis=1)[:,None]; return np.stack([s,-np.cross(s,f),f],1)
A2=A.reshape(N*3,-1)
def proj(x):
    C=x[:6*nc].reshape(nc,6); P=B+(A2@x[6*nc:]).reshape(N,3); q=np.einsum('ijk,ik->ij',bas(C)[ci],P-C[ci,:3]); z=np.maximum(q[:,2],.1); xy=q[:,:2]/z[:,None]; r2=(xy**2).sum(1)[:,None]; return xy*(1+K1*r2+K2*r2*r2)*F+[W_/2,H_/2]
cz=np.array([CAM[c][2] for c in cs]); pr=[(ix[n],v,s) for n,(v,s) in PRIOR.items()]
def res(x):
    C=x[:6*nc].reshape(nc,6); return np.concatenate([((proj(x)-uv)*wt).ravel(),(C[:,2]-cz)/.25,C[:,5]/2.,np.array([(x[6*nc+i]-v)/s for i,v,s in pr])])
x0=np.concatenate([np.concatenate([CAM[c] for c in cs]),[INIT[n] for n in names]]).astype(float)
s=least_squares(res,x0,loss='soft_l1',f_scale=1.2,x_scale=np.concatenate([np.tile([1,1,.3,1,1,1],nc),np.ones(len(names))]),max_nfev=150)
sd=np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac))); C=s.x[:6*nc].reshape(nc,6)
for i,c in enumerate(cs): print(c,np.round(C[i],2),'sd',np.round(sd[6*i:6*i+3],2))
print('  '.join(f'{n} {s.x[6*nc+i]:.2f}({sd[6*nc+i]:.2f})' for i,n in enumerate(names) if n[0]!='_'))
e=(proj(s.x)-uv)
for i,o in enumerate(OBS):
    if np.abs(e[i]).max()>1.6: print('big',o[0],round(o[1],1),round(o[2],1),[ (q.d,q.c) if isinstance(q,L) else q for q in o[3:6]],np.round(e[i],1))
print('rms',np.sqrt(np.mean(e**2)),'n',N,'nfev',s.nfev)
if len(sys.argv)>2:
    f=sys.argv[2]; P=json.load(open(f)) if os.path.exists(f) else {}
    for i,c in enumerate(cs): q=C[i]; P[str(c)]=[round(float(v),3) for v in (q[0],q[1],q[2],q[3],q[4],FOV,q[5])]
    json.dump(dict(sorted(P.items(),key=lambda q:float(q[0]))),open(f,'w'),indent=0)
