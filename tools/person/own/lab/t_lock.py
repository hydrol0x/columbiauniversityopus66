from fuzz import *; import time
def one(n,again=False):
    s=get(n,again); t=time.time(); colour(s,log=lambda *a:0 if a[0]=="light" else print(*a)); b=head(s); s.M,s.eye=cam_e(s,0); t1=time.time(); o=hair(s); s.beard=beard(s); s.gl=glasses(s); b.look[1:3]=getattr(s,'hairtone',b.look[1:3]); print(n,'skin %.1f hair %.1f s'%(t1-t,time.time()-t1),getattr(o,'lockkind','')); return s,b,o
if __name__=='__main__':
    R=[]; mode=sys.argv[2] if len(sys.argv)>2 else ''
    for n in sys.argv[1].split():
        s,b,o=one(n,'again' in mode); c=b8(srgb(np.exp(s.l))); h=Head(b,c[...,::-1].copy(),s.nrm); X=()
        if hasattr(o,'col'): X=(Hair(o),); sp=np.dstack([b8(srgb(o.col))])*1; a=o.alpha[...,None]; sp=(sp*a+np.array([40,160,60])*(1-a)).astype(np.uint8); sp=cv2.resize(sp,(420,262),interpolation=cv2.INTER_AREA)
        else: sp=np.zeros((262,420,3),np.uint8)
        if s.beard is not None: X=X+(Hair(s.beard),)
        if s.gl is not None: X=X+(Frame(*s.gl),)
        V=[view(y,4 if abs(y)<100 else 8,1.0,24,at=(0,0,1.60)) for y in (0,40,-90,180)]
        if 'zoom' in mode: 
            u=s.p[:468,:2]; c0=(u.min(0)+u.max(0))/2; r=(u.max(0)-u.min(0)).max()*.75; x0,y0=(c0-r).astype(int); x1,y1=(c0+r).astype(int); Z=np.eye(4); N=len(s.im); k=N/(2*r); Z[0,0]=Z[1,1]=k; Z[0,3]=-(c0[0]/N*2-1)*k; Z[1,3]=-(1-c0[1]/N*2)*k; a=np.pad(s.im,((0,0),(0,0),(0,0)))[max(0,y0):y1,max(0,x0):x1]; P=[cv2.resize(a,(700,700),interpolation=cv2.INTER_AREA),b8(srgb(draw(h,Z@s.M,s.eye,(700,700),light='flat',extra=X)[...,:3]))]
        else: P=[cv2.resize(s.im,(420,420),interpolation=cv2.INTER_AREA),sp]+[b8(srgb(draw(h,*q,(420,420),light='neutral',extra=X)[...,:3])) for i,q in enumerate([(s.M,s.eye)]+V)]
        R.append(np.vstack(P)); h.free(); [x.free() for x in X]
    cv2.imwrite(L+(sys.argv[3] if len(sys.argv)>3 else 'v.jpg'),np.hstack(R)[...,::-1])
