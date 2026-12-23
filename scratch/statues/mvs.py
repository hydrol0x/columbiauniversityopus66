"""mvs.py CLIP lo hi x0 x1 y0 y1 z0 z1 refs|step : plane-sweep depth of what stands inside a box (levelled SfM frame of CLIP_top.npz), merged to a point cloud CLIP_pts.npz (measuring only)"""
import sys,cv2,numpy as np,math
from al import cams
import pycolmap
cv2.setNumThreads(1); F=180/math.tan(math.radians(55.5/2)); KK=np.array([[F,0,320],[0,F,180],[0,0,1.]])
y,x=np.mgrid[0:360,0:640].astype(np.float32); p=np.stack([(x-319.5)/F,(y-179.5)/F],-1); r2=(p**2).sum(-1,keepdims=True); q=p*(1-.08*r2+.01*r2*r2)*F; MX,MY=(q[...,0]+319.5).astype(np.float32),(q[...,1]+179.5).astype(np.float32)
_c={}; MINC=2
def im(clip,n):
    if n not in _c: _c[n]=cv2.cvtColor(cv2.remap(cv2.imread(f'{clip}/n{n:06d}.png'),MX,MY,cv2.INTER_CUBIC),cv2.COLOR_BGR2GRAY).astype(np.float32); 
    return _c[n]
def depth(clip,C,G,z0,ref,lo,hi,nd=90,win=7,nn=6):
    """depth map of ref over the box lo..hi (levelled frame)"""
    R,c=C[ref]; cor=np.array([[a,b,d] for a in (lo[0],hi[0]) for b in (lo[1],hi[1]) for d in (lo[2],hi[2])])+[0,0,z0]; X=cor@G; q=(X-c)@R.T
    if q[:,2].max()<.5: return None
    q[:,2]=np.maximum(q[:,2],.3); uv=q[:,:2]/q[:,2:]*F+[320,180]; u0,v0=np.clip(np.floor(uv.min(0)-4),0,[639,359]).astype(int); u1,v1=np.clip(np.ceil(uv.max(0)+4),0,[640,360]).astype(int)
    if u1-u0<20 or v1-v0<20: return None
    zn,zf=max(q[:,2].min(),.6),q[:,2].max(); ctr=X.mean(0); a=ctr-c; L=np.linalg.norm(a); cand=[]
    for n,(Rn,cn) in C.items():
        if n==ref: continue
        b=ctr-cn; an=math.degrees(math.acos(np.clip(a@b/L/np.linalg.norm(b),-1,1))); qn=(ctr-cn)@Rn.T; e=(np.linalg.norm(cn-c)/L)
        if qn[2]<.5 or an<2.5 or an>16 or not .6<np.linalg.norm(b)/L<1.6: continue
        cand.append((abs(an-6),n))
    # neighbours spread over both sides
    nb=[]; cand=sorted(cand)
    for _,n in cand:
        if all(abs(n-m)>=5 for m in nb): nb.append(n)
        if len(nb)==nn: break
    if len(nb)<3: return None
    A=im(clip,ref)[v0:v1,u0:u1]; box=lambda i: cv2.boxFilter(i,-1,(win,win)); mA=box(A); vA=box(A*A)-mA*mA+2.; iz=np.linspace(1/zf,1/zn,nd); best=np.full((nd,)+A.shape,-1,np.float32); T0=np.array([[1,0,u0],[0,1,v0],[0,0,1.]])
    N=[im(clip,n) for n in nb]; Hs=[(C[n][0]@R.T,C[n][0]@(c-C[n][1])) for n in nb]
    for k,w in enumerate(iz):
        S=[]
        for (Rr,t),B in zip(Hs,N):
            H=KK@(Rr+np.outer(t,[0,0,w]))@np.linalg.inv(KK)@T0; W=cv2.warpPerspective(B,H,(A.shape[1],A.shape[0]),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderValue=-999); mB=box(W); vB=box(W*W)-mB*mB+2.; s=(box(A*W)-mA*mB)/np.sqrt(vA*vB); s[(W<-1)]=-1; S.append(s)
        S=np.sort(np.stack(S),0); best[k]=S[-max(3,len(nb)//2):].mean(0)
    i=best.argmax(0); s=best.max(0); i1=np.clip(i,1,nd-2); g=np.take_along_axis; a0,a1,a2=(g(best,(i1+d)[None],0)[0] for d in (-1,0,1)); off=np.clip((a0-a2)/(2*(a0-2*a1+a2)-1e-6),-1,1); wz=iz[0]+(i1+off)*(iz[1]-iz[0]); z=1/wz; ok=(s>.55)&(i>0)&(i<nd-1)
    # second peak must be clearly lower
    b2=best.copy(); kk=np.arange(nd)[:,None,None]; b2[np.abs(kk-i)<6]=-1; ok&=(s-b2.max(0))>.02
    return dict(ref=ref,u0=u0,v0=v0,z=z.astype(np.float32),s=s,ok=ok,nb=nb)
def fuse(clip,C,G,z0,D,lo,hi,tol=.012):
    P,Nn,W=[],[],[]
    for d in D:
        R,c=C[d['ref']]; v,u=np.nonzero(d['ok']); z=d['z'][v,u]; X=(np.stack([(u+d['u0']+.5-320)/F*z,(v+d['v0']+.5-180)/F*z,z],1))@R+c; cnt=np.zeros(len(X)); av=X.copy()
        for e in D:
            if e is d: continue
            Re,ce=C[e['ref']]; q=(X-ce)@Re.T; m=q[:,2]>.4; uv=np.zeros((len(X),2)); uv[m]=q[m,:2]/q[m,2:]*F+[320,180]; ui=np.floor(uv[:,0]).astype(int)-e['u0']; vi=np.floor(uv[:,1]).astype(int)-e['v0']; m&=(ui>=0)&(vi>=0)&(ui<e['z'].shape[1])&(vi<e['z'].shape[0]); j=np.nonzero(m)[0]; ze=e['z'][vi[j],ui[j]]; o=e['ok'][vi[j],ui[j]]&(np.abs(ze/q[j,2]-1)<tol); j=j[o]; cnt[j]+=1; q2=q[j]*(ze[o]/q[j,2])[:,None]; av[j]+=q2@Re+ce
        k=cnt>=MINC; av=av[k]/(cnt[k]+1)[:,None]; L=av@G.T-[0,0,z0]; g=((L>lo)&(L<hi)).all(1); vd=(c-av[g]); vd/=np.linalg.norm(vd,axis=1,keepdims=True); P.append(L[g]); Nn.append(vd@G.T); W.append(cnt[k][g])
    return np.concatenate(P),np.concatenate(Nn),np.concatenate(W)
if __name__=='__main__':
    clip=sys.argv[1]; b=list(map(float,sys.argv[2:8])); lo,hi=np.array(b[::2]),np.array(b[1::2]); refs=[int(r) for r in sys.argv[8].split(',')]
    t=np.load(clip+'_top.npz'); C=cams(pycolmap.Reconstruction(clip+'_sfm/0')); G=t['R']; k0=t['k0']; z0=float(t['z0'])
    # levelled frame: L = G@X - G@... (see top.py: X-K0 then rotation, minus z0)
    off=np.load(clip+'_off.npy'); 
    lo2=lo+[off[0],off[1],0]; hi2=hi+[off[0],off[1],0]; D=[]
    import time; t0=time.time()
    for r in refs:
        r=min(C,key=lambda n:abs(n-r)); d=depth(clip,C,G,off[2],r,lo2,hi2)
        if d: D.append(d); print(r,d['z'].shape,round(d['ok'].mean(),2),len(d['nb']),round(time.time()-t0,1),flush=True)
    P,N,W=fuse(clip,C,G,off[2],D,lo2,hi2); P-=[off[0],off[1],0]; np.savez_compressed(clip+'_pts.npz',P=P.astype(np.float32),N=N.astype(np.float32),W=W); print('points',len(P))
