import os; os.environ['OMP_NUM_THREADS']='1'
import sys,json,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/butler4k_l'); from obs import O; from scipy.optimize import least_squares
from ba4 import R
XC,YF=-.37,-210.0; TOT=7*3.655   # X of the outermost bay is held
def proj(P,c,f,k,k2=0): q=(P-c[:3])@R(*c[3:6]).T; xy=q[:,:2]/q[:,2:]; r2=(xy**2).sum(1,keepdims=True); return xy*(1+k*r2+k2*r2*r2)*f+[1920,1080]
F=['A','B','C','D']; NF=6*len(F); D={}
for f in F:
    o=O[f]; D[f]=(np.array(['gau'.index(q[0]) for q in o]),np.array([q[1] for q in o],float),np.array([1 if q[2] in(0,2) else -1 for q in o]),np.array([q[2]<2 for q in o]),np.array([[q[3],q[4]] for q in o],float))
# s: per group hw,zs,zh,y,extra ;  bay of u is 7th
def pts(f,s):
    g,k,sg,top,_=D[f]; hw=np.array([s[0],s[4],s[9]])[g]; z0=np.array([42.97,s[5],s[10]])[g]; z1=np.array([s[2],s[6],s[11]])[g]; y=np.array([YF,s[7],s[12]])[g]; ex=np.array([s[3],s[8],s[13]])[g]; tot=np.array([TOT,TOT,s[14]])[g]; b=(tot-1.5*ex)/7
    z0=z0+(g==2)*(f=='C')*s[1]*0; return np.stack([XC+s[1]+k*b+np.sign(k)*np.where(abs(k)==1,1,1.5)*(k!=0)*ex+sg*hw,y,np.where(top,z1,z0)],1)
N=15
def fo(x,f): return x[N+NF+(4 if f=='D' else f!='A')]*1000
def res(x):
    r=[]
    for i,f in enumerate(F):
        w=1 if f!='D' else 2
        r.append(w*(proj(pts(f,x),x[N+6*i:N+6+6*i],fo(x,f),*(x[N+NF+2:N+NF+4] if f!='D' else (0,0)))-D[f][4]).ravel())
    r.append([x[1]*100,(x[N+NF+4]-2.0526)*300,*((x[N+18:N+21]-np.array([-0.406000,-118.282000,43.448000]))*np.array([3,3,20])),(x[12]+217.9)*20,(x[14]-TOT)*100]); return np.concatenate(r)
x0=np.r_[.78,0,45.75,0,.65,62.4,64.85,-210.4,0,.65,68.6,69.9,-218,0,TOT, -1,-155,55,-89.5,-5,2, -1,-166,55,-89.3,-5,2, -2,-134,55.6,-89.7,-5,2, -1.5,-94,41.5,-90,4,0, 3.2,3.2,0,0,2.0526]
if __name__=='__main__':
    r=least_squares(res,x0,loss='soft_l1',f_scale=2,x_scale=np.r_[np.ones(N)*.1,np.ones(NF),.1,.1,.1,.1,.1],max_nfev=200); x=r.x; e=res(x)[:-7].reshape(-1,2); print(r.nfev,'rms px',np.sqrt((e**2).mean()),'median',np.median(np.hypot(*e.T)))
    C=np.linalg.pinv(r.jac.T@r.jac)*2; sd=np.sqrt(np.diag(C))
    for n,a,b in zip('hw_g x0 zh_g ex_g hw_a zs_a zh_a y_a ex_a hw_u zs_u zh_u y_u ex_u tot_u'.split(),x,sd): print(n,'%.3f +- %.3f'%(a,b),end=' | ')
    print()
    for i,f in enumerate(F): print(f,x[N+6*i:N+6+6*i].round(3))
    print('f k',x[N+NF:].round(4)); json.dump({f:[*x[N+6*i:N+6+6*i],fo(x,f),*(x[N+NF+2:N+NF+4] if f!='D' else (0,0))] for i,f in enumerate(F)},open('/tmp/claude-0/s/948675706019/scratchpad/butler4k_l/ba.json','w'))
    j=0
    for f in F:
        for g in 'gau':
            m=[(q,e[j+n]) for n,q in enumerate(O[f]) if q[0]==g]
            if m and len(sys.argv)>1: print(f,g,' '.join('%d%s(%.0f,%.0f)'%(q[1],['TL','TR','BL','BR'][q[2]],d[0],d[1]) for q,d in m if q[1]%2==1 or q[1]==0))
        j+=len(O[f])
