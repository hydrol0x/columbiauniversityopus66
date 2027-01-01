from beard import *
Z=dict(mou=[165,167,164,393,391,0,37,267],tuft=[17,18,83,313,200,199,201,421],jawL=[172,136,150,169,210,214],jawR=[397,365,379,394,430,434],chin=[152,148,377,175,171,396])
for k in range(1,26):
    n='t%02d'%k; s=get(n)
    if s is None: continue
    N=len(s.im); In=lin(s.im/255.); w=np.ptp(s.p[:468,0]); l0=np.log(np.maximum(In,3e-3)); l=cv2.GaussianBlur(l0,(0,0),max(1.,w*.006)); P=s.p[:,:2]; L_=l.mean(2); f=l0.mean(2); hf=cv2.GaussianBlur(np.abs(cv2.GaussianBlur(f,(0,0),w*.003)-cv2.GaussianBlur(f,(0,0),w*.009)),(0,0),w*.012)
    def z(q): m=np.zeros((N,N),np.uint8); cv2.fillConvexPoly(m,cv2.convexHull(P[q].astype('f4')).astype(int),1); return (m>0)&(s.mask[...,3]+s.mask[...,1]>.7)
    ok=z([50,101,118,117,123,187])|z([280,330,347,346,352,411]); r=lambda m:np.array([np.median(L_[m]),np.median((l[...,0]-l[...,1])[m]),np.median((l[...,1]-l[...,2])[m]),np.median(hf[m])]); R=r(ok); out=[]
    for q in Z.values():
        m=z(q)
        if m.sum()<20: out.append('   -'); continue
        v=r(m); out.append('%5.2f %5.2f %5.2f %4.1f'%(v[0]-R[0],v[1]-R[1],v[2]-R[2],v[3]/R[3]))
    print(n,' | '.join(out))
