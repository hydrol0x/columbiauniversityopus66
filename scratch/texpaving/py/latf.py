"""lat.py : lattice of the herringbone in the film (autocorrelation of rectified ground): W and L from the repeat along and across the rows"""
import sys,json,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; X=S+'texpaving/'
P=json.load(open(S+'refvid/tour.poses.json')); z=np.load(S+'refvid/index.npz'); ss=z['tour_s']; Q=z['tour_x']; F.lens('tour'); F.size(3840,2160); mm=2.; N=1000; out=[]
for a in open(X+'latf.txt'):
    if not a.strip(): continue
    s,x,y=a.split()[:3]; x,y=float(x),float(y); im=F.film('tour',s); c=P[s]; q=Q[list(ss).index(int(s))].reshape(-1,3); q=q[np.isfinite(q[:,0])]; d=np.hypot(q[:,0]-x,q[:,1]-y); zz=np.median(q[np.argsort(d)[:9],2])
    g=np.stack(np.meshgrid((np.arange(N)-N/2)*mm/1000,(N/2-np.arange(N))*mm/1000),-1).reshape(-1,2); uv,_=v.project(np.c_[x+g[:,0],y+g[:,1],np.full(len(g),zz)],c); m=(uv.reshape(N,N,2)-.5).astype(np.float32); ok=(m[...,0]>2)&(m[...,0]<3837)&(m[...,1]>2)&(m[...,1]<2157)
    o=cv2.remap(im,m[...,0],m[...,1],cv2.INTER_AREA if 0 else cv2.INTER_CUBIC); cv2.imwrite(f'{X}f4/latf_{s}.jpg',o); L=np.log(o.astype(np.float32).mean(-1)+8); k=ok.astype(np.float32); bl=lambda t,r:cv2.GaussianBlur(t,(0,0),r); h=np.where(ok,L-bl(L*k,30)/np.maximum(bl(k,30),1e-3),0); h=np.clip(bl(h,1.5),-.25,.25)
    def ac(t): f=np.fft.rfft2(t,(2*N,2*N)); return np.fft.fftshift(np.fft.irfft2(f*np.conj(f)))
    A=ac(h)/np.maximum(ac(k),2e4); C=N; best=[]
    for name,ax in (('rows EW',0),('rows NS',1)):
        T=A if ax==0 else A.T
        def peak(lo,hi,tr,horiz):
            r=int(tr/mm); B=T[C-r:C+r+1,C+int(lo/mm):C+int(hi/mm)] if horiz else T[C+int(lo/mm):C+int(hi/mm),C-r:C+r+1]; j=np.unravel_index(B.argmax(),B.shape); return (j[1]*mm+int(lo/mm)*mm if horiz else j[0]*mm+int(lo/mm)*mm),B.max()/A[C,C]
        w=peak(120,175,10,True); l=peak(250,340,14,False); best.append((w[1]+l[1],name,w,l))
    b=max(best); W=b[2][0]/2**.5; Ln=b[3][0]/2**.5; out.append((W,Ln,b[2][1],b[3][1])); print(s,b[1],f'W {W:.1f} L {Ln:.1f} ratio {Ln/W:.2f} corr {b[2][1]:.2f} {b[3][1]:.2f}')
o=np.array([t for t in out if min(t[2:])>.12]); print(len(o),'good; median W L ratio',np.median(o[:,0]).round(1),np.median(o[:,1]).round(1),np.median(o[:,1]/o[:,0]).round(2))
