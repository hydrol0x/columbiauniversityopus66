import sys,time,itertools; from cufit2 import *
h=float(sys.argv[2]) if len(sys.argv)>2 else .575; K=stations(); K[:,0]+=[.1,-.75,0]; t0=time.time(); tm=float(sys.argv[1])
if len(sys.argv)>3: K=np.load(sys.argv[3])
def corners(K,n): return project(beam(K,h)[[0,-1]],cams[n])
# assignment of the measured corners
best=None
for r in range(4):
    for sg in (1,-1):
        pm=[(r+sg*i)%4 for i in range(4)]; e=sum(((corners(K,n)[0][pm]-np.array(CAP[n]))**2).sum() for n in CAP)
        if best is None or e<best[0]: best=(e,pm)
pm=best[1]; ea=min(((sum(((corners(K,n)[1][list(ab)]-np.array(ARM[n]))**2).sum() for n in ARM)),ab) for ab in itertools.permutations(range(4),2) if (ab[0]-ab[1])%2); ab=list(ea[1]); print('caps',pm,round(best[0]),'arm',ab,round(ea[0]))
TT={}
def R(x):
    K=x.reshape(-1,2,3); Bm=beam(K,h); r=[]
    for n in O:
        Q=project(Bm,cams[n]); a,b=MS[n]; m=np.zeros((a.stop-a.start,b.stop-b.start),np.uint8); q=np.round((Q-[b.start,a.start])*16).astype(np.int32)
        for i in range(len(Q)-1): cv2.fillConvexPoly(m,cv2.convexHull(np.r_[q[i],q[i+1]]),1,shift=4)
        if n not in TT: TT[n]=cv2.GaussianBlur(T[n][a,b].astype(np.float32),(0,0),2.)[::2,::2]
        r.append((cv2.GaussianBlur(m.astype(np.float32),(0,0),2.)[::2,::2]-TT[n]).ravel()*14/np.sqrt(T[n].sum())*2); g=np.sqrt(3000/T[n].sum()); r.append((Q[0][pm]-np.array(CAP[n])).ravel()*.22*g)
        if n in ARM: r.append((Q[-1][ab]-np.array(ARM[n])).ravel()*.15*g)
        r.append(((Q.reshape(-1,2)[Q[...,1].argmin()]-np.array(CR[n]))*.1*g) if n in CR else np.zeros(2))
    return np.concatenate(r)
x=K.copy().ravel(); x0=x.copy(); nx=len(x); wreg=np.tile([.02,.02,.02,.02,.02,.02],len(K))
smo=lambda x:(lambda Y:(Y[2:]-2*Y[1:-1]+Y[:-2]).ravel())(x.reshape(-1,2,3)[:,0]); s0=smo(x0); eq=lambda x:(lambda L:(L[1:]-L[:-1])*1.)(np.linalg.norm(np.diff(x.reshape(-1,2,3)[:,0],axis=0),axis=1)); q0=eq(x0)
def tw(x):
    Y=x.reshape(-1,2,3); d=np.gradient(Y[:,0],axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); v=Y[:,1]-d*(Y[:,1]*d).sum(1,keepdims=True); v/=np.linalg.norm(v,axis=1,keepdims=True); o=[]
    for i in range(len(v)-1): c=np.cross(d[i],d[i+1]); w=v[i]+np.cross(c,v[i])+np.cross(c,np.cross(c,v[i]))/(1+d[i]@d[i+1]+1e-3); o.append(v[i+1]-w)      # turn of the section beyond what the bend itself brings
    o=np.array(o); return np.concatenate([(o[1:]-o[:-1]).ravel()*TWS,o.ravel()*TWS*.25])
TWS=1.
E_=lambda x: np.concatenate([tw(x),R(x),np.sqrt(wreg)*(x-x0),.6*smo(x),.3*(eq(x)-q0)])
lam=.1; r=E_(x)
while time.time()-t0<tm:
    A=np.zeros((len(r),nx),np.float32)
    for i in range(nx): y=x.copy(); y[i]+=.04; A[:,i]=(E_(y)-r)/.04
    H=A.T@A; b=A.T@r; ok=False
    for _ in range(5):
        y=x+np.clip(-np.linalg.solve(H+lam*np.diag(np.diag(H)),b),-.3,.3); r2=E_(y)
        if (r2**2).sum()<(r**2).sum(): ok=(r**2).sum()-(r2**2).sum()>1e-3*(r**2).sum(); x,r=y,r2; lam=max(lam*.3,1e-4); break
        lam*=5
    print(round(time.time()-t0,1),round((r**2).sum(),3),iou(x.reshape(-1,2,3),h),flush=True)
    if not ok: break
K=x.reshape(-1,2,3); K[:,1]/=np.linalg.norm(K[:,1],axis=1,keepdims=True); np.save('curlK.npy',K); print(np.round(K,2).tolist())
print('corner error px',{round(n/29.97-1):np.round(np.linalg.norm(corners(K,n)[0][pm]-np.array(CAP[n]),axis=1),1).tolist() for n in CAP}); B=beam(K,h); print('z',B[...,2].min(),B[...,2].max())
W=[]
for n in O:
    o=cv2.imread('fcu/n%06d.png'%n); Q=project(B,cams[n]); o=cv2.resize(o,None,fx=5,fy=5,interpolation=cv2.INTER_CUBIC); o=cv2.convertScaleAbs(o,alpha=1.5,beta=5)
    for m,c in ((T[n],(60,255,60)),(pmask(K,cams[n],h)[0],(60,60,255))): cv2.polylines(o,[q*5+2 for q in cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)[0]],True,c,1)
    for i in range(0,len(Q),3): cv2.polylines(o,[np.int32(Q[i]*5)],True,(0,200,255) if i else (255,0,255),1)
    for k in range(4): cv2.polylines(o,[np.int32(Q[:,k]*5)],False,(255,200,0),1)
    a=np.array(O[n]); cx,cy=(a.min(0)+a.max(0))/2; X,Y=int(np.clip(cx*5-600,0,2000)),int(np.clip(cy*5-330,0,1140)); o=o[Y:Y+660,X:X+1200]; W.append(o)
cv2.imwrite('cf.jpg',np.vstack([np.hstack(W[:2]),np.hstack(W[2:])]))
