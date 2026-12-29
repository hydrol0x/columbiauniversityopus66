# beards: found by colour and place, kept as they are in the skin's picture; where they stand out or hang, a shell with locks as for the hair
from skull import *
OUT=[61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]
def beardness(s):
    """0..1 for every pixel of the frame: hair of a beard. Hair is darker than the skin beside it without being redder, as shade is; or paler and greyer, but that only where the face hangs below its chin"""
    N=len(s.im); In=lin(s.im/255.); w=np.ptp(s.p[:468,0]); l=np.log(np.maximum(In,3e-4)); l=cv2.GaussianBlur(l,(0,0),max(1.,w*.007)); m=s.mask; P=s.p[:,:2]; ref=np.zeros((N,N),np.uint8)
    for q in ([50,101,118,117,123,187],[280,330,347,346,352,411]): cv2.fillConvexPoly(ref,cv2.convexHull(P[q].astype('f4')).astype(int),1)
    ok=(ref>0)&(m[...,3]>.8); L_=l.mean(2); L0=np.median(L_[ok]); Gg=l[...,0]-l[...,1]; G0=np.median(Gg[ok]); d=L0-L_; g=G0-Gg
    ax=P[152]-P[10]; ax=ax/np.linalg.norm(ax); face=m[...,3]+m[...,1]; hang=[]
    for k in (176,148,152,377,400):
        q=P[k]+ax*np.linspace(0,1.,120)[:,None]*w; v=samp(face.astype('f4'),q[:,0][None],q[:,1][None])[0]; o=np.nonzero(v<.5)[0]; hang.append((o[0] if len(o) else 119)/119.)
    s.hang=float(np.median(hang)); pale=A.smooth(.10,.17,s.hang); up=np.zeros((N,N),np.uint8); lips=np.zeros((N,N),np.uint8); cv2.fillPoly(lips,[np.round(P[OUT]*16).astype(int)],255,cv2.LINE_AA,4); nose=np.zeros((N,N),np.uint8); cv2.fillConvexPoly(nose,cv2.convexHull(P[[98,97,2,326,327,4,48,278]].astype('f4')).astype(int),255); r=max(1,int(w*.006)); nose=cv2.dilate(nose,np.ones((3,3)),iterations=r)
    dark=A.smooth(.35,.8,d)*A.smooth(-.02,.14,g); very=A.smooth(1.3,2.0,d)*A.smooth(-.25,-.05,g); grey=A.smooth(.10,.26,g)*pale; yy=(np.stack(np.meshgrid(np.arange(N),np.arange(N)),-1)-P[152])@ax; hang_=A.smooth(-.02*w,.05*w,yy)*pale; B=np.clip(np.maximum(np.maximum(dark,very),np.maximum(grey,hang_)),0,1); on=np.clip(face,0,1)*(1-m[...,2]); B=B*s.bz*on*(1-lips/255.)*(1-cv2.GaussianBlur(nose,(0,0),r)/255.); z_=np.zeros((N,N),np.uint8); cv2.fillConvexPoly(z_,cv2.convexHull(P[[165,167,164,393,391,0,37,267,92,322]].astype('f4')).astype(int),1); s.mou=float(B[z_>0].mean()); lat=np.abs((np.stack(np.meshgrid(np.arange(N),np.arange(N)),-1)-P[152])@np.array([-ax[1],ax[0]]))/w; gate=A.smooth(.12,.35,s.mou); B=B*(gate+(1-gate)*A.smooth(.30,.18,lat)); s.B=B.astype('f4'); return s.B
if __name__=='__main__':
    R=[]
    for n in sys.argv[1].split():
        s=get(n)
        if s is None: continue
        s.bz=beard_zone(s); B=beardness(s); s.B=B; u=s.p[:468,:2]; c0=(u.min(0)+u.max(0))/2; r=(u.max(0)-u.min(0)).max()*.7; x0,y0=np.maximum(0,(c0-r).astype(int)); x1,y1=(c0+r).astype(int); f=lambda a:cv2.resize(a[y0:y1,x0:x1],(300,300),interpolation=cv2.INTER_AREA); R.append(np.vstack([f(s.im[...,::-1].copy()),f(cv2.cvtColor((B*255).astype(np.uint8),cv2.COLOR_GRAY2BGR))])); q=s.p[:468,:2]; w=np.ptp(q[:,0]); below=B[int(s.p[152,1]+.03*w):].sum()/w**2; print(n,'mouth %.2f'%s.mou,'hang %.2f'%s.hang,'beard area %.3f below the chin %.3f'%(B.sum()/w**2,below))
    cv2.imwrite(L+'v2.jpg',np.vstack([np.hstack(R[i:i+8]+[R[0]*0]*(8-len(R[i:i+8]))) for i in range(0,len(R),8)]))
