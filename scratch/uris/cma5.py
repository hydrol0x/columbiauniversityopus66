import json,numpy as np,cv2,sys,time
from orth import v
from scipy.interpolate import CubicSpline
C={int(k):c for k,c in json.load(open('poses6.json')).items()}
M={380:[(12,297),(17,275),(20,268),(30,267),(43,261),(60,274),(80,292),(93,298),(95,290),(98,280),(104,271),(112,264),(125,261),(142,259),(146,285),(139,298),(137,303),(141,310),(145,312),(149,311),(153,305),(157,298),(160,294),(189,293),(195,312),(195,322),(183,337),(172,342),(150,343),(118,339),(90,335),(75,335),(58,334),(35,315),(13,300)],
382:[(330,229),(337,210),(341,200),(355,204),(388,223),(397,226),(402,208),(407,195),(412,187),(425,184),(438,185),(447,205),(447,212),(445,222),(448,229),(455,235),(461,237),(466,234),(472,226),(476,216),(479,212),(512,213),(520,222),(525,244),(515,256),(500,262),(490,265),(470,268),(455,268),(440,264),(395,263),(372,262),(350,243),(331,233)],
374:[(240,198),(248,195),(262,202),(271,209),(276,205),(279,196),(285,191),(292,188),(298,187),(306,185),(310,203),(321.5,205),(325,222),(324,238),(305,238),(290,236),(272,232),(258,224),(240,208)],
372:[(125,213),(136,205),(148,211),(160,219),(165,216),(172,208),(179,204),(186,200),(193,197),(199,197),(202,213),(207.5,214),(208.5,232),(208,243),(190,246),(172,243),(160,240),(147,235),(125,218)]}
DC={374:[(236,204),(262,215),(268,240),(236,240)],372:[(120,212),(150,226),(156,245),(120,245)]}
Z=2
BB={s:(int(min(a for a,b in p))-14,int(min(b for a,b in p))-14,int(max(a for a,b in p))+14,int(max(b for a,b in p))+14) for s,p in M.items()}
def ras(s,polys):
    x0,y0,x1,y1=BB[s]; im=np.zeros(((y1-y0)*Z,(x1-x0)*Z),np.uint8)
    for p in polys: cv2.fillConvexPoly(im,np.round((p-np.array([x0,y0]))*Z*16).astype(np.int32),1,shift=4) if len(p)==4 else cv2.fillPoly(im,[np.round((p-np.array([x0,y0]))*Z).astype(np.int32)],1)
    return im
T={s:ras(s,[np.array(p,float)]) for s,p in M.items()}; W={s:1-ras(s,[np.array(DC[s],float)]) if s in DC else np.ones_like(T[s]) for s in M}
# stations from the right end P to the left end A: centre x y z, and the direction of the section's "v" axis
K0=np.array([[3.66,52.4,48.17],[2.75,53.0,47.55],[1.9,53.25,47.15],[1.0,53.2,47.1],[.25,53.15,47.45],[0,53.2,48.2],[0,53.5,49.1],[-.1,54.3,49.7],[-.5,55.0,49.6],[-1.3,55.2,48.9],[-1.9,54.6,47.8],[-1.7,53.6,47.15],[-1.95,52.7,47.45],[-2.45,52.15,48.05],[-3.0,51.7,48.65]])
V0=np.array([[-.3,.25,.9],[-.35,.1,.93],[0,0,1],[.3,0,.95],[.75,0,.6],[1,0,.1],[1,0,0],[1,.1,0],[.7,.7,0],[.2,1,.2],[0,1,-.2],[0,.3,-.95],[-.2,-.1,-.95],[-.4,-.25,-.85],[-.4,-.25,-.85]],float)
n=len(K0); H=.62
def model(q,m=6):
    c=K0+q[:3*n].reshape(n,3); vv=V0+q[3*n:6*n].reshape(n,3); t=np.arange(n); f=np.linspace(0,n-1,(n-1)*m+1); cs=CubicSpline(t,c); vs=CubicSpline(t,vv); P=cs(f); Tn=cs(f,1); Tn/=np.linalg.norm(Tn,axis=1)[:,None]; V=vs(f); V-=(V*Tn).sum(1)[:,None]*Tn; V/=np.linalg.norm(V,axis=1)[:,None]+1e-9; U=np.cross(Tn,V); h=H
    return np.stack([P+h*(-U+V),P+h*(U+V),P+h*(U-V),P+h*(-U-V)],1),P,Tn,V     # S,4,3
PT={'P1':(2.99,52.06,48.69),'P2':(3.79,52.92,48.79),'P3':(4.22,52.82,47.71),'P4':(3.65,51.78,47.53)}
IP=json.load(open('ip.json')) if False else None
import tri6
CE={380:[(142,259),(131,267),(124,280),(127,295)],382:[(438,185),(433,193),(430,205),(433,216)],374:[(306,185.5),(296,190.5),(288.5,199),(291,208)],372:[(199,197),(186,201),(178,210),(181,219)]}
AC={380:[(25,295),(40,303),(60,311),(75,318)],382:[(345,233),(365,241),(385,250)]}
PC={380:[(160,294.5),(189,293.5),(195,322),(165.5,327)],382:[(479.5,215),(512,213),(525,244),(497.5,250)],374:[(303.5,206.5),(321.5,205),(325,222.5),(305,224.5)],372:[(184.5,215.5),(207.5,214),(208.5,232.5),(187.5,235.5)]}
def feat(s,uv):
    c=0; L=uv[18:52,0]; Q=np.array(CE[s]); c+=np.minimum(((L[:,None]-Q[None])**2).sum(-1).min(0),49).mean()*.004
    c+=np.minimum(((uv[0]-np.array(PC[s]))**2).sum(-1),49).mean()*.003
    if s in AC: Q=np.array(AC[s]); d=np.minimum(((uv[-16:,:,None]-Q[None,None])**2).sum(-1).min(0),49).mean(1); c+=d.min()*.008
    return c
def cost(q,full=False):
    S,P,Tn,V=model(q); s4=S.reshape(-1,3); e=0; o={}
    for s in M:
        uv=v.project(s4,C[s],v.K1)[0].reshape(-1,4,2); e+=feat(s,uv); polys=[np.array([uv[i,k],uv[i,(k+1)%4],uv[i+1,(k+1)%4],uv[i+1,k]]) for i in range(len(uv)-1) for k in range(4)]+[uv[0],uv[-1]]
        im=ras(s,polys); x=((im!=T[s])*W[s]).sum()/T[s].sum(); e+=x; o[s]=round(float(x),3)
    r=0
    for i,k in enumerate(('P1','P2','P3','P4')): r+=.04*min(np.sum((S[0,j]-np.array(PT[k]))**2) for j in range(4))
    # crest edge points must lie on some corner line
    for p in ((-.02,54.6,50.33),(.35,53.44,49.84),(.65,52.71,49.22),(1.21,52.54,48.41),(1.7,53.15,47.96),(-1.43,52.56,48.59),(-2.19,51.14,49.54),(-2.6,50.64,49.35),(.33,54.7,49.11)): r+=.05*min(1,np.min(np.sum((s4-np.array(p))**2,1)))
    PTv=V[:-1]-(V[:-1]*Tn[1:]).sum(1)[:,None]*Tn[1:]; PTv/=np.linalg.norm(PTv,axis=1)[:,None]; tw=(np.cross(PTv,V[1:])*Tn[1:]).sum(1); r+=1.2*np.sum(tw**2)
    ds0=np.linalg.norm(np.diff(P,axis=0),axis=1); kap=np.linalg.norm(np.diff(Tn,axis=0),axis=1)/ds0; r+=.02*np.sum(np.maximum(0,kap*H-.85)**2)
    zz=S[:,:,2].min(1); r+=4*(zz[8:24].min()-46.45)**2+4*(zz[58:74].min()-46.45)**2
    E=S[-1]; r+=.02*sum(min(1,np.min(np.sum((E-np.array(p))**2,1))) for p in ((-2.19,51.14,49.54),(-2.6,50.64,49.35)))
    zmin=S[:,:,2].min(); r+=5*max(0,46.42-zmin)**2+3*max(0,S[:,:,2].max()-50.35)**2
    # smoothness and touch with the first guess
    d2=np.diff(P,2,axis=0); r+=.6*np.sum(np.linalg.norm(d2,axis=1)**2); r+=.004*np.sum(q[:3*n]**2)+.01*np.sum(q[3*n:]**2)
    ds=np.linalg.norm(np.diff(P,axis=0),axis=1); r+=.05*np.var(ds)*len(ds)
    return (2*e+r,o,r) if full else 2*e+r
if __name__=='__main__':
    rng=np.random.default_rng(1); N=6*n; x=np.load('init5.npy'); print(cost(x,True)); lam=28; mu=14; w=np.log(mu+.5)-np.log(np.arange(1,mu+1)); w/=w.sum(); me=1/np.sum(w**2); cc=4/(N+4); cs_=(me+2)/(N+me+5); c1=2/((N+1.3)**2+me); cm=min(1-c1,2*(me-2+1/me)/((N+2)**2+me)); c1*=(N+5)/6; cm=min(1-c1,cm*(N+5)/6); D=np.ones(N); pc=np.zeros(N); ps=np.zeros(N); sg=.07; chi=np.sqrt(N)*(1-1/(4*N)); t0=time.time(); best=(9,None); it=0
    while time.time()-t0<float(sys.argv[1]):
        z=rng.standard_normal((lam,N)); y=z*np.sqrt(D); X=x+sg*y; f=np.array([cost(a) for a in X]); o=np.argsort(f)[:mu]
        if f[o[0]]<best[0]: best=(f[o[0]],X[o[0]].copy())
        yw=w@y[o]; x=x+sg*yw; ps=(1-cs_)*ps+np.sqrt(cs_*(2-cs_)*me)*yw/np.sqrt(D); sg*=np.exp((cs_/1.5)*(np.linalg.norm(ps)/chi-1)); pc=(1-cc)*pc+np.sqrt(cc*(2-cc)*me)*yw; D=(1-c1-cm)*D+c1*pc**2+cm*(w@(y[o]**2)); it+=1
        if it%200==0: print(it,round(best[0],4),round(sg,4),flush=True)
    q=best[1]; np.save('curlq5.npy',q); print(cost(q,True)); print(np.round(K0+q[:3*n].reshape(n,3),2).tolist())
