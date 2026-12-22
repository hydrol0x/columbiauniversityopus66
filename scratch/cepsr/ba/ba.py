# joint fit of cameras, one lens per film, and named building measures. Points: obs/KEY.txt lines  u v  X Y Z  with names or numbers (offsets allowed: XD+.36)
import sys,re; from cam import *
from scipy.optimize import least_squares
V=json.load(open(D+'vars.json'))        # name: [value, sigma]
def terms(e):
    r=[]; 
    for s,k,n in re.findall(r'([+-]?)(?:([\d.]+)\*)?([A-Za-z_]\w*|[\d.]+)',e): r.append(((-1. if s=='-' else 1.)*float(k or 1),n if n[0].isalpha() else float(n)))
    return r
keys=sys.argv[1:]; O={}
for k in keys:
    R=[l.split('#')[0].split() for l in open(D+'obs/'+k.replace(':','_')+'.txt')]; O[k]=[(float(r[0]),float(r[1]),[terms(t) for t in r[2:5]],k) for r in R if r]
    if os.path.exists(D+'obs/'+k.replace(':','_')+'x.txt'): O[k]+=[(float(r[0]),float(r[1]),[terms(t) for t in r[2:5]],k+'x') for r in (l.split('#')[0].split() for l in open(D+'obs/'+k.replace(':','_')+'x.txt')) if r]
C=cams(); st=json.load(open(D+'start.json')); cam0=[np.array(C.get(k) or st[k],float) for k in keys]; idx=[0,1,2,3,4,6]; films=sorted({k.split(':')[0] for k in keys}); names=[n for n in V if any(q[1]==n for k in keys for o in O[k] for t in o[2] for q in t)]
L0=[LENS[f][:2] for f in films]; n=len(keys)
def unpack(p):
    cs=[p[6*i:6*i+6] for i in range(n)]; ls=p[6*n:6*n+2*len(films)].reshape(-1,2); vs=dict(zip(names,p[6*n+2*len(films):])); return cs,ls,vs
def proj(X,c,fov,k): q=(X-c[:3])@basis(c[3],c[4],c[5]).T; xy=q[:,:2]/q[:,2:]; r2=(xy**2).sum(1,keepdims=True); return xy*(1+k*r2)*focal(fov)+[W/2,H/2]
def pts(k,vs): return np.array([[ sum(s*(vs[q] if isinstance(q,str) else q) for s,q in t) for t in o[2]] for o in O[k]])
UV=[np.array([[o[0],o[1]] for o in O[k]]) for k in keys]
UVr=None
def und(uv,k):      # pixels were read in pictures undistorted with LENS (as shown); bring them back to the raw frame
    f,_=k.split(':'); fov,k1,k2=LENS[f]
    if k1==0: return uv
    q=(uv-[W/2,H/2])/focal(fov); r2=(q**2).sum(1,keepdims=True); return q*(1+k1*r2+k2*r2*r2)*focal(fov)+[W/2,H/2]
PICK=json.load(open(D+'picklens.json')) if os.path.exists(D+'picklens.json') else {}
def raw(uv,k):
    f=k.split(':')[0]; fov,k1,k2=PICK.get(k) or PICK.get(f,(50,0,0))
    if k1==0: return uv
    q=(uv-[W/2,H/2])/focal(fov); r2=(q**2).sum(1,keepdims=True); return q*(1+k1*r2+k2*r2*r2)*focal(fov)+[W/2,H/2]
RW=[np.concatenate([raw(u[None],o[3]) for u,o in zip(U,O[k])]) for U,k in zip(UV,keys)]
def res(p,full=False):
    cs,ls,vs=unpack(p); r=[]
    for i,k in enumerate(keys): l=ls[films.index(k.split(':')[0])]; r.append((proj(pts(k,vs),cs[i],l[0],l[1])-RW[i])/3)
    if full: return r
    return np.concatenate([a.ravel() for a in r]+[np.array([(vs[m]-V[m][0])/V[m][1] for m in names]), np.array([(l[1])/.1 for l in ls]), np.array([c[5]/4 for c in cs])])
p0=np.concatenate([np.concatenate([c[idx] for c in cam0]),np.array(L0).ravel(),[V[m][0] for m in names]]).astype(float)
r=least_squares(res,p0,loss='soft_l1',x_scale=np.concatenate([np.ones(6*n),np.tile([1,.03],len(films)),np.full(len(names),.2)]),max_nfev=400); cs,ls,vs=unpack(r.x); E=res(r.x,True)
print('lens',{f:np.round(l,4).tolist() for f,l in zip(films,ls)})
for k,c,e,o in zip(keys,cs,E,O[k0] if False else [O[k] for k in keys]):
    d=np.hypot(*(e*3).T); print(k,np.round(c,3).tolist(),'median %.1f px'%np.median(d))
    for q,a,b in zip(o,e*3,d):
        if b>5: print(f'    {q[0]:.0f} {q[1]:.0f} {[ "".join(("-" if s<0 else "+")+str(n) for s,n in t) for t in q[2]]}  off {a[0]:+.1f} {a[1]:+.1f}')
J=np.linalg.pinv(r.jac.T@r.jac); s=np.sqrt(np.diag(J))[6*n+2*len(films):]
print(' '.join(f'{m}={vs[m]:.2f}({V[m][0]:.2f},±{q:.2f})' for m,q in zip(names,s)))
C=cams(); lj=json.load(open(D+'lens.json')) if os.path.exists(D+'lens.json') else {}
for f,l in zip(films,ls): lj[f]=[float(l[0]),float(l[1]),0.]
for k,c in zip(keys,cs): C[k]=[round(float(q),4) for q in (*c[:5],ls[films.index(k.split(':')[0])][0],c[5])]
json.dump(C,open(CJ,'w'),indent=0); json.dump(lj,open(D+'lens.json','w')); json.dump({m:float(vs[m]) for m in names},open(D+'solved.json','w'),indent=0)
