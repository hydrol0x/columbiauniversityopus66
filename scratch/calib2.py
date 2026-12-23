import pickle,sys,os,math; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); from video_match import *
from scipy.optimize import least_squares
S='/tmp/claude-0/s/948675706019/scratchpad/'; D={}
for n in ('poses0','poses1','A','B'):
    if os.path.exists(S+n+'.pkl'): D.update(pickle.load(open(S+n+'.pkl','rb')))
use=[s for s in sorted(D) if D[s].get('P') is not None and D[s]['n']>300]; 
def proj(P,c,L):
    f,k1,k2,asp=L; q=(P-c[:3])@basis(c[3],c[4],c[5]).T; z=np.maximum(q[:,2],.1); x=q[:,0]/z; y=q[:,1]/z; r2=x*x+y*y; d=1+k1*r2+k2*r2*r2; return np.stack([x*d*f*asp+W/2,y*d*f+H/2],1)
hg={s:D[s].get('ground',D[s]['at'][2]-1.6) for s in use}
Q={}
for s in use: i=np.random.RandomState(1).permutation(len(D[s]['P']))[:350]; Q[s]=(D[s]['P'][i],D[s]['uv'][i])
def one(s,L,c0):
    P,uv=Q[s]; sc=np.array([2,2,.3,1,1,.5])
    def res(v,T): c=v*sc; r=proj(P,c,L)-uv; n=np.sqrt((r**2).sum(1)); w=np.sqrt(np.log1p((n/T)**2))*T/np.maximum(n,1e-6); return np.concatenate([(r*w[:,None]).ravel(),[(c[2]-hg[s]-1.6)/.2*20,c[5]*10]])
    best=None
    for st in ([0,0],[8,0],[-8,0],[0,8],[0,-8]):
        c=np.array(c0,float).copy(); c[0]+=st[0]; c[1]+=st[1]; v=c/sc
        for T in (25,8,3): r=least_squares(res,v,args=(T,),max_nfev=25); v=r.x
        if best is None or r.cost<best[0]: best=(r.cost,v*sc)
    n=np.linalg.norm(proj(P,best[1],L)-uv,axis=1); return best[0]/len(P),best[1],(n<3).mean()
if __name__=='__main__':
    from multiprocessing import Pool
    jobs=[(v,k1,k2) for v in (54,58,62,66,70) for k1,k2 in ((0,0),(-.06,0),(-.12,.02),(-.2,.05))]
    def J(j):
        v,k1,k2=j; L=[180/math.tan(math.radians(v)/2),k1,k2,1]; R=[one(s,L,[*D[s]['cam'][:5],0]) for s in use]; return j,R
    print(use)
    with Pool(4) as p:
        for j,R in p.imap(J,jobs): print(j,'cost %.2f'%np.mean([min(r[0],12) for r in R]),'in %.2f'%np.mean([r[2] for r in R]),' '.join('%.2f'%r[2] for r in R),flush=True)
