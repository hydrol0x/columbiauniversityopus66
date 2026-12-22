import cv2,numpy as np,sys
def period(a,axis,lo,hi):
    a=a.astype(float); a=a-cv2.GaussianBlur(a,(0,0),hi); n=a.shape[axis]; w=np.hanning(n); w=w[:,None] if axis==0 else w[None]
    F=np.abs(np.fft.rfft(a*w,8*n,axis=axis))**2; P=F.mean(1-axis); f=np.arange(len(P))/(8*n); ok=(f>1/hi)&(f<1/lo); k=np.argmax(np.where(ok,P,0)); return 1/f[k],P[k]/P[ok].mean()
def bond(a,cl=4,ch=14,show=False):
    """course period, then Flemish peak at (1/pitch, 1/(2 course)) in the 2-D spectrum"""
    a=a.astype(float); a=np.log(a+5); a=a-cv2.GaussianBlur(a,(0,0),ch); h,w=a.shape; a=a/(cv2.GaussianBlur(a*a,(0,0),ch*2)**.5+1e-6); W=np.outer(np.hanning(h),np.hanning(w)); H2,W2=4*max(256,h),4*max(256,w); F=np.abs(np.fft.fft2(a*W,(H2,W2)))**2; fy=np.fft.fftfreq(H2)[:,None]; fx=np.fft.fftfreq(W2)[None]
    P=np.where((np.abs(fx)<.02)&(fy>1/ch)&(fy<1/cl),F,0); k=np.unravel_index(np.argmax(P),P.shape); c=1/fy[k[0],0]; fxc=fx[0,k[1]]
    out=[('course',c)]
    for nm,m in (('half-course',.5),('same course',0.)):
        fy0=m/c; Q=np.where((np.abs(np.abs(fy)-fy0)<.12/c)&(np.abs(fx)>.10/c)&(np.abs(fx)<.75/c),F,0); s=[]
        for _ in range(3):
            k=np.unravel_index(np.argmax(Q),Q.shape); s.append((round(1/abs(fx[0,k[1]])/c,2),round(fy[k[0],0]*c,3),round(F[k]/F[(np.abs(np.abs(fy)-fy0)<.12/c)&(np.abs(fx)>.10/c)&(np.abs(fx)<.75/c)].mean(),1))); Q=np.where((np.abs(np.abs(fx)-abs(fx[0,k[1]]))<.03/c),0,Q)
        out.append((nm,s))
    return out
