# what more pictures of the same head add: made-up heads seen by MediaPipe from in front, half left, half right (or many small turns), each picture fitted with the identity shared
from fit import *      # before make: that puts side A's folder first, which has a fit.py too
from make import *; from synth import eyes_front; import see, time
if __name__=='__main__' and sys.argv[1]=='make':
    g=G(); r=np.random.default_rng(77); m=ids(); names=('arjun','jiwon','kwame','rosa','samira','tobin'); D=[]
    for i in range(int(sys.argv[2])):
        c=r.normal(size=m.sum())*.95; ex=np.zeros(len(g.en)); V=g.settle(g.V0+np.tensordot(c.astype('f4'),g.B[m],1)); V=eyes_front(V); b=quick(V); n=names[r.integers(6)]; h=Head(b,FA+n+'_c.jpg',FA+n+'_n.jpg'); b.look[1:3]*=.7; dist=float(np.exp(r.uniform(np.log(.4),np.log(.9)))); fov=2*np.degrees(np.arctan(.19/dist)); q=dict(c=c,X=V[lm().t].astype('f4'),dist=dist,see=[])
        for yaw in (0,-28,28,-10,10,-20,20): M,e=view(yaw+r.normal()*2,r.normal()*4,dist,fov); a=b8(srgb(draw(h,M,e,(512,512),light='neutral')[...,:3]*1.2)); p=see.points(a); q['see'].append((yaw,None if p is None else p[0]))
        h.free(); D.append(q); print(i,flush=True)
    pickle.dump(D,open(L+'w/multi.pkl','wb'))
def alone(P,size,sid=1.):
    """what one picture says about the identity by itself: precision (without what is known about people beforehand) and precision times estimate"""
    m=lm(); ni=len(m.id); o=solve(P,size); Ho=o.H; k=np.r_[np.arange(7),np.arange(7+ni,len(Ho))]; i=np.arange(7,7+ni); S=Ho[np.ix_(i,i)]-Ho[np.ix_(i,k)]@np.linalg.solve(Ho[np.ix_(k,k)]+1e-9*np.eye(len(k)),Ho[np.ix_(k,i)]); return S-np.eye(ni)/sid**2,S@o.ci
def joint(parts,sid=1.): ni=len(lm().id); return np.linalg.solve(np.eye(ni)/sid**2+sum(p[0] for p in parts),sum(p[1] for p in parts))
if __name__=='__main__' and sys.argv[1]=='eval':
    D=pickle.load(open(L+'w/multi.pkl','rb')); g=G(); m=lm(); B=g.B[m.id]; ext=np.nonzero((g.G['skin_exterior']>.5)&(g.G['ears']<.5)&(g.V0[:,2]>.06)&(g.V0[:,1]>.19)&(g.V0[:,1]<.36))[0][::5]; sk=np.nonzero((g.G['skin_exterior']>.5)&(g.G['ears']<.5)&(g.V0[:,1]>.20))[0][::15]; Bf=np.concatenate([B[:,ext],B[:,sk]],1).astype(float); n1=len(ext); V0=np.concatenate([g.V0[ext],g.V0[sk]]); nose=np.nonzero(g.G['nose_region'][ext]>.5)[0]
    def err(a,b):
        X,Y=a[:n1],b[:n1]; mx,my=X.mean(0),Y.mean(0); U,S_,V=np.linalg.svd((Y-my).T@(X-mx)); q=np.array([1,1,np.sign(np.linalg.det(U@V))]); R=U@np.diag(q)@V; s=(S_*q).sum()/((X-mx)**2).sum(); Z=(a-mx)@R.T*s+my; d=np.linalg.norm(Z-b,axis=1); return [np.sqrt((d[:n1]**2).mean())*1000,np.sqrt((d[n1:]**2).mean())*1000,np.sqrt(((Z-b)[:n1,2]**2).mean())*1000,np.sqrt((d[nose]**2).mean())*1000]
    sets={'the mean head':(),'one picture':(0,),'front + half left':(0,1),'front + half left + half right':(0,1,2),'a turn before the camera (7 views)':(0,3,4,5,6,1,2)}; R={k:[] for k in sets}
    for q in D:
        true=V0+np.tensordot(q['c'],Bf,1); S={}
        for k,(yaw,P) in enumerate(q['see']):
            if P is not None: S[k]=alone(P,(512,512))
        if 0 not in S: continue
        for name,v in sets.items():
            c=np.zeros(len(m.id)) if not v else joint([S[k] for k in v if k in S]); R[name].append(err(V0+np.tensordot(c,Bf,1),true))
        if len(R['one picture'])%5==0: print(len(R['one picture']),flush=True)
    for k,v in R.items(): v=np.array(v); print('%-38s face %.2f mm, whole skull %.2f, depth %.2f, nose %.2f  (%d heads)'%(k,*v.mean(0),len(v)))
