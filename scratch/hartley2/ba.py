import os; os.environ["OPENBLAS_NUM_THREADS"]=os.environ["OMP_NUM_THREADS"]="1"
import numpy as np, sys, json, math
from scipy.optimize import least_squares
W_,H_,FOV,K1,K2=640,360,55.5,-.08,.01
F=H_/2/math.tan(math.radians(FOV)/2)
exec(open(sys.argv[1] if len(sys.argv)>1 else 'obs.py').read())
cs=sorted(CAM); nm=lambda q:q[0] if isinstance(q,tuple) else q
names=sorted({nm(q) for o in OBS for q in o[3:6] if isinstance(q,(str,tuple))}); nc=len(cs); ix={n:i for i,n in enumerate(names)}
B=np.zeros((len(OBS),3)); Vi=np.full((len(OBS),3),len(names))
for i,o in enumerate(OBS):
    for k,q in enumerate(o[3:6]):
        if isinstance(q,tuple): Vi[i,k]=ix[q[0]]; B[i,k]=q[1]
        elif isinstance(q,str): Vi[i,k]=ix[q]
        else: B[i,k]=q
ci=np.array([cs.index(o[0]) for o in OBS]); uv=np.array([[o[1],o[2]] for o in OBS],float); wt=np.array([[o[6],o[7]] if len(o)>6 else (1,1) for o in OBS],float)
def bas(c):
    a,b,r=np.radians(c[:,3]),np.radians(c[:,4]),np.radians(c[:,5]); f=np.stack([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)],1); u0=np.stack([np.sin(a)*np.sin(r),-np.cos(a)*np.sin(r),np.cos(r)],1); s=np.cross(f,u0); s/=np.linalg.norm(s,axis=1)[:,None]; return np.stack([s,-np.cross(s,f),f],1)
def proj(x):
    C=x[:6*nc].reshape(nc,6); V=np.append(x[6*nc:],0); P=B+V[Vi]; q=np.einsum('ijk,ik->ij',bas(C)[ci],P-C[ci,:3]); z=np.maximum(q[:,2],.1); xy=q[:,:2]/z[:,None]; r2=(xy**2).sum(1)[:,None]; return xy*(1+K1*r2+K2*r2*r2)*F+[W_/2,H_/2]
cz=np.array([CAM[c][2] for c in cs]); pr=[(ix[n],v,s) for n,(v,s) in PRIOR.items() if n in ix]
def res(x):
    C=x[:6*nc].reshape(nc,6); r=[((proj(x)-uv)*wt).ravel(),(C[:,2]-cz)/.15,C[:,5]/1.5]; r.append(np.array([(x[6*nc+i]-v)/s for i,v,s in pr])); return np.concatenate(r)
x0=np.concatenate([np.concatenate([CAM[c] for c in cs]),[INIT[n] for n in names]]).astype(float)
s=least_squares(res,x0,loss='soft_l1',f_scale=1.5,x_scale=np.concatenate([np.tile([1,1,.3,1,1,1],nc),np.ones(len(names))]),max_nfev=80)
sd=np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac))); C=s.x[:6*nc].reshape(nc,6)
for i,c in enumerate(cs): print(c,np.round(C[i],2),'sd',np.round(sd[6*i:6*i+3],2))
print('  '.join(f'{n} {s.x[6*nc+i]:.2f}({sd[6*nc+i]:.2f})' for i,n in enumerate(names)))
e=(proj(s.x)-uv)*wt
for i,o in enumerate(OBS):
    if np.abs(e[i]).max()>2.2: print('big',o,np.round(e[i],1))
print('rms',np.sqrt(np.mean(e**2)),s.nfev)
if len(sys.argv)>2:
    P=json.load(open(sys.argv[2]))
    for i,c in enumerate(cs): q=C[i]; P[str(c)]=[round(float(v),3) for v in (q[0],q[1],q[2],q[3],q[4],FOV,q[5])]
    json.dump(dict(sorted(P.items(),key=lambda q:int(q[0]))),open(sys.argv[2],'w'),indent=0)
