"""Curl's beam from its outline in a dozen frames with consistent cameras"""
import sys,cv2,numpy as np,time,json
from curl0 import stations,mask,undistort,project,beam
A=sys.argv[1:]; import simjob as J
z=np.load('fc_sim.npz'); p=dict(s=float(z['s']),R=z['R'],t=z['t']); C=J.cams(J.S+'fc_sfm/0'); want=[int((s+1)*29.97) for s in (371,372,373,374,375,376.5,378,379,380,381,382,383,384)]; NS=sorted({min(C,key=lambda n:abs(n-w)) for w in want}); cams={n:J.topose(*J.world(p,*C[n])) for n in NS}
K=stations(); F={n:undistort(cv2.imread('fc/n%06d.png'%n)) for n in NS}
def seg(n,m,kn=45):      # the black steel in the frame: GrabCut round the present outline
    f=F[n]; g=np.full(m.shape,2,np.uint8); r=cv2.dilate(m,np.ones((kn,kn))); g[r==0]=0; hsv=f.astype(int); dark=(f.max(2)<92)&((f[...,1].astype(int)-f[...,0])<4); g[(r>0)&dark]=3; g[cv2.erode(m,np.ones((21,21)))>0]=1; g[f.min(2)>120]=0; cv2.grabCut(f,g,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK); s=((g==1)|(g==3)).astype(np.uint8); s=cv2.morphologyEx(s,cv2.MORPH_OPEN,np.ones((3,3))); q,l,st,_=cv2.connectedComponentsWithStats(s); s=(l==1+np.argmax(st[1:,4])).astype(np.uint8) if q>1 else s; fi=f.astype(int); veg=(fi[...,0]-fi[...,2]<3)&(f.max(2)>34); s[cv2.morphologyEx(veg.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))>0]=0; return cv2.morphologyEx(s,cv2.MORPH_CLOSE,np.ones((5,5)))
def shift(K,d): K=K.copy(); K[:,0]+=d; return K
def iou(a,b): return (a&b).sum()/max((a|b).sum(),1)
M={}; 
def segall(K,kn=45): 
    for n in NS:
        m=mask(K,cams[n]); 
        if m.sum()>300 and m[:,0].sum()+m[:,-1].sum()<60: M[n]=seg(n,m,kn)
def sheet(K,out):
    T=[]
    for n in M:
        o=F[n].copy(); 
        for m,c in ((M[n],(60,255,60)),(mask(K,cams[n]),(60,60,255))): cv2.drawContours(o,cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)[0],-1,c,1)
        ys,xs=np.nonzero(M[n]); cy,cx=int(ys.mean()),int(xs.mean()); x0,y0=np.clip(cx-130,0,380),np.clip(cy-75,0,210); o=cv2.resize(o[y0:y0+150,x0:x0+260],None,fx=2.4,fy=2.4,interpolation=cv2.INTER_CUBIC); cv2.putText(o,'%.1f'%(n/29.97-1),(5,20),0,.6,(0,255,255),2); T.append(o)
    while len(T)%3: T.append(T[0]*0)
    cv2.imwrite(out,np.vstack([np.hstack(T[i:i+3]) for i in range(0,len(T),3)]))
def soft(m): return cv2.GaussianBlur(m.astype(np.float32),(0,0),2.2)[::2,::2]
if __name__=='__main__':
    t0=time.time(); segall(K); print({n:round(iou(mask(K,cams[n]),M[n]),3) for n in M}); 
    # first a common shift of the whole piece, then every station
    def cost(K): return sum(((soft(mask(K,cams[n]))-S[n])**2).sum()/M[n].sum() for n in M)
    S={n:soft(M[n]) for n in M}; best=cost(K); step=.3
    while step>.02:
        ok=False
        for ax in range(3):
            for sg in (1,-1): d=np.zeros(3); d[ax]=sg*step; c=cost(shift(K,d)); 
            for sg in (1,-1):
                d=np.zeros(3); d[ax]=sg*step; c=cost(shift(K,d))
                if c<best: best=c; K=shift(K,d); ok=True; break
        if not ok: step/=2
    print('shifted',round(time.time()-t0,1),{n:round(iou(mask(K,cams[n]),M[n]),3) for n in M},K.mean(0)[0]); segall(K,19); sheet(K,'cf0.jpg'); S={n:soft(M[n]) for n in M}
    x0=K.copy().ravel(); wreg=np.tile([.25,.25,.25,.15,.15,.15],len(K)); x=x0.copy(); R=lambda x: np.concatenate([(soft(mask(x.reshape(-1,2,3),cams[n],h=.62))-S[n]).ravel()/np.sqrt(M[n].sum())*10 for n in M]); lam=1.; r=R(x); tm=float(A[0]) if A else 60
    def smo(x): Y=x.reshape(-1,2,3)[:,0]; return (Y[2:]-2*Y[1:-1]+Y[:-2]).ravel()
    s0=smo(x0); J_=lambda r,x: (r**2).sum()+((x-x0)**2*wreg).sum()+.3*((smo(x)-s0)**2).sum(); nx=len(x); Sm=np.zeros((len(s0),nx)); 
    for i in range(nx): e=np.zeros(nx); e[i]=1; Sm[:,i]=smo(e)
    while time.time()-t0<tm:
        Jc=np.zeros((len(r),nx),np.float32)
        for i in range(nx): y=x.copy(); y[i]+=.05; Jc[:,i]=(R(y)-r)/.05
        H=Jc.T@Jc+np.diag(wreg)+.3*Sm.T@Sm; b=Jc.T@r+wreg*(x-x0)+.3*Sm.T@(smo(x)-s0); done=True
        for _ in range(5):
            d=np.clip(-np.linalg.solve(H+lam*np.diag(np.diag(H)),b),-.25,.25); y=x+d; r2=R(y)
            if J_(r2,y)<J_(r,x): x,r=y,r2; lam=max(lam*.4,1e-3); done=False; break
            lam*=4
        print(round(time.time()-t0,1),'cost',round(J_(r,x),3),{n:round(iou(mask(x.reshape(-1,2,3),cams[n]),M[n]),3) for n in M},flush=True)
        if done: break
    K=x.reshape(-1,2,3); K[:,1]/=np.linalg.norm(K[:,1],axis=1,keepdims=True); np.save('curlK.npy',K); sheet(K,'cf1.jpg'); print('{'+', '.join('{{%.2ff, %.2ff, %.2ff}, {%.2ff, %.2ff, %.2ff}}'%tuple(k.ravel()) for k in K)+'}')
