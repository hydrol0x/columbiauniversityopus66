import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606/tools')
from video_match import *
from scipy.optimize import least_squares
import json
def bundle(frames,init,cams,priors={},rollw=2.,save=None,quiet=False,fix=(),eye=None):
    """frames {sec: (scale,ox,oy,[(X,Y,Z,u,v[,w])])} with X.. numbers, names or lambdas over a dict; vertical edges: Z=None"""
    ns=[n for n in init if n not in fix]; x0=[init[n] for n in ns]; F=list(frames); free=[0,1,2,3,4,6]; Z0=[]; 
    for f in F:
        for i,p in enumerate(frames[f][3]):
            if p[2] is None: ns.append((f,i)); x0.append(52.)
    for f in F: x0+= [cams[f][i] for i in (0,1,2,3,4)]+[cams[f][5] if len(cams[f])>5 else 0.]
    nb=len(ns)
    def ev(q,N): return N[q] if isinstance(q,str) else q(N) if callable(q) else q
    def res(x,full=False):
        N=dict(zip(ns,x[:nb])); N.update({n:init[n] for n in fix}); out=[]; C={}
        for k,f in enumerate(F):
            c=x[nb+6*k:nb+6*k+6]; cam=[c[0],c[1],c[2],c[3],c[4],55.5,c[5]]; C[f]=cam; sc,ox,oy,P=frames[f]
            A=np.array([[ev(p[0],N),ev(p[1],N),N[(f,i)] if p[2] is None else ev(p[2],N)] for i,p in enumerate(P)]); uv,z=project(A,cam)
            r=(uv-np.array([[ox+p[3]/sc,oy+p[4]/sc] for p in P]))*np.array([[p[5] if len(p)>5 else 1.] for p in P]); r[z<.3]=300; out.append(r.ravel()); 
        flat=np.concatenate(out+[[x[nb+6*k+5]*rollw for k in range(len(F))],[(N[n]-v)/s for n,(v,s) in priors.items()],[(x[nb+6*k+2]-N['zd']-eye[0])/eye[1] for k,f in enumerate(F) if eye and f in eye[2]]])
        return (N,C,out) if full else flat
    s=least_squares(res,x0,loss='soft_l1',f_scale=1.5,x_scale='jac',max_nfev=60); N,C,out=res(s.x,True)
    if not quiet:
        print('cost %.1f'%s.cost,{k:round(float(v),2) for k,v in N.items() if isinstance(k,str)})
        for f,r in zip(F,out):
            print(f,np.round(C[f],2)); r=r.reshape(-1,2)
            for i,(p,q) in enumerate(zip(frames[f][3],r)):
                if np.hypot(*q)>2.5: print('    pick',i,p[3:5],'res',np.round(q,1))
    if save:
        PF='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606/poses_mine.json'; K=json.load(open(PF))
        for f in F: K[str(f)]=[round(float(v),3) for v in C[f]]
        json.dump(K,open(PF,'w'),indent=0)
    return N,C
