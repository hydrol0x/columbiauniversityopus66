# small bundle adjustment: cameras + named coordinates. A coordinate is a number, a variable name, or (name, offset)
from pnp import *
class BA:
    def __init__(s): s.v={}; s.obs=[]; s.cam={}; s.pri=[]
    def var(s,n,g,sig=None): s.v[n]=g; (s.pri.append((n,g,sig)) if sig else None)
    def camera(s,k,g): s.cam[k]=list(g)
    def P(s,k,x,y,z,uv,w=1): s.obs.append(('P',k,(x,y,z),uv,w))
    def VL(s,k,x,y,uv,w=1): s.obs.append(('L',k,((x,y,35.),(x,y,70.)),uv,w))
    def LN(s,k,a,b,uv,w=1): s.obs.append(('L',k,(a,b),uv,w))
    def init(s,k,spread=((-6,0,6),(-6,0,6),(-10,0,10)),zg=None):
        V=s.v; co=lambda c: V[c] if isinstance(c,str) else c; pts=[]; ln=[]
        for t,kk,g,uv,w in s.obs:
            if kk!=k or w<.5: continue
            if t=='P': pts.append(([co(q) for q in g],uv))
            else: ln.append(([co(q) for q in g[0]],[co(q) for q in g[1]],uv))
        import io,contextlib; best=None
        for a in spread[2]:
            g=list(s.cam[k]); g[3]+=a; c=solve(g,pts,ln,zg=zg,wz=3,verbose=False)
            e=[np.linalg.norm(proj([p],c)[0]-uv) for p,uv in pts]
            for A,B,q in ln:
                x,y=proj([A,B],c); d=y-x; n=np.array([-d[1],d[0]])/np.linalg.norm(d); e.append(abs(np.dot(np.array(q)-x,n)))
            m=np.sum(np.arctan(np.array(e)/8)**2)
            if best is None or m<best[0]: best=(m,c,e)
        print('init',k,np.round(best[1],2),np.round(best[2],1)); s.cam[k]=list(best[1])
    def run(s,roll=1.,soft=10,verbose=True):
        cn=list(s.cam); vn=list(s.v); x0=np.array([q for k in cn for q in s.cam[k]]+[s.v[n] for n in vn],float); nc=6*len(cn)
        def unpack(x): return {k:x[6*i:6*i+6] for i,k in enumerate(cn)},{n:x[nc+i] for i,n in enumerate(vn)}
        def co(c,V): return V[c] if isinstance(c,str) else V[c[0]]+c[1] if isinstance(c,tuple) else c
        def res(x,raw=False):
            C,V=unpack(x); r=[]
            for t,k,g,uv,w in s.obs:
                c=C[k]
                if t=='P': e=(proj([[co(q,V) for q in g]],c)[0]-uv)*w; r+=[e[0],e[1]]
                else:
                    a,b=proj([[co(q,V) for q in g[0]],[co(q,V) for q in g[1]]],c); d=b-a; n=np.array([-d[1],d[0]])/(np.linalg.norm(d)+1e-9); r.append(float(np.dot(np.array(uv)-a,n))*w)
            r=np.array(r); 
            if raw: return r
            r=np.arctan(r/soft)*soft; p=[(V[n]-g)/sg for n,g,sg in s.pri]+[C[k][5]*roll for k in cn]
            for f in s.extra: p.append(f(C,V))
            return np.concatenate([r,p])
        s.extra=getattr(s,'extra',[]); sol=least_squares(res,x0,x_scale=np.array([1,1,.3,1,1,1]*len(cn)+[.5]*len(vn)),max_nfev=400); C,V=unpack(sol.x)
        if verbose:
            r=res(sol.x,True); i=0; bad=[]
            for t,k,g,uv,w in s.obs:
                n=2 if t=='P' else 1; e=np.abs(r[i:i+n]).max(); i+=n
                if e>5: bad.append((k,t,g if t=='P' else g[0][:2],uv,np.round(r[i-n:i],1)))
            print('rms',round(float(np.sqrt((r**2).mean())),2),'cost',round(sol.cost,1)); [print('  bad',b) for b in bad]
            for k in cn: print(k,np.round(C[k],2))
            print({n:round(float(q),2) for n,q in V.items()})
        for k in cn: save(k,C[k])
        return C,V
