import sys; sys.argv=['x']
exec(open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/cf.py').read())
from scipy.optimize import least_squares
from itertools import product
V={v_['q']:v_ for v_ in Vw}
def pr(v_,P): q=(np.atleast_2d(P)-v_['p'])@v_['B'].T; return np.stack([((q[:,0]/q[:,2]*v_['f']+1920)*v_['s']+v_['tx'])*2,((q[:,1]/q[:,2]*v_['f']+1080)*v_['s']+v_['ty'])*2],-1)
for q in V: 0 and print(q,V[q]['p'].round(1),'px/m at 5 m from centre',round(float(np.hypot(*(pr(V[q],[[0,53,47.5]])-pr(V[q],[[0,53,48.5]]))[0])),1))
E_={'drone2:388':[(258,131),(307,92),(350,142),(297,178)],'drone1:222':[(263,136),(317,98),(364,149),(306,187)],'tour:372':[(257,167),(319,162),(326,214),(260,222)],'tour:378':[(264,167),(322,160),(345,212),(280,224)],'tour:382':[(306,165),(359,158),(384,206),(337,219)]}
A_=dict(E_); E_={k:A_[k] for k in ('tour:372','tour:378','tour:382')}
W_={'drone2:388':A_['drone2:388'],'drone1:222':A_['drone1:222'],'drone2:394':[(378,82),(419,121),(417,163),(372,122)],'drone2:396':[(389,95),(428,136),(428,172),(387,131)]}
def solve(T,free=True,comb=None):
    qs=list(T); best=(1e9,)
    for sh in product(range(4),repeat=len(qs)-1) if comb is None else [comb]:
        sh=(0,)+tuple(sh); 
        def res(x,full=False):
            P=x[:12].reshape(4,3); r=[]
            for k,q in enumerate(qs):
                d=x[12+2*k:14+2*k]; uv=pr(V[q],P)+d; t=np.array([T[q][(i+sh[k])%4] for i in range(4)],float); r+=list((uv-t).ravel()/2); r+=list(d/6)
            e=[P[(i+1)%4]-P[i] for i in range(4)]; L=[np.linalg.norm(a) for a in e]; r+=[(l-np.mean(L))/.03 for l in L]; r+=[e[i]@e[(i+1)%4]/.05 for i in range(4)]; r+=[(P[0]+P[2]-P[1]-P[3])[j]/.03 for j in range(3)]
            return np.array(r)
        x0=np.r_[np.tile([1.,53,47.8],4)+np.random.default_rng(0).normal(0,.5,12),np.zeros(2*len(qs))]
        s=least_squares(res,x0,max_nfev=60)
        if s.cost<best[0]: best=(s.cost,sh,s.x,np.abs(s.fun).max())
    return best
for n,T in (('E',E_),('W',W_)):
    b=solve(T); P=b[2][:12].reshape(4,3); print(n,'cost',round(b[0],2),b[1]); print(P.round(3)); print('side',[round(float(np.linalg.norm(P[(i+1)%4]-P[i])),3) for i in range(4)],'centre',P.mean(0).round(3),'normal',np.cross(P[1]-P[0],P[3]-P[0]).round(3),'shifts',b[2][12:].round(1))
