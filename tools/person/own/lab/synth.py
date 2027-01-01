# made-up people of GNM's own space with known shape and camera, as MediaPipe sees them: how far its points are off, by point and by axis
from make import *; import see, time
def eyes_front(V,yaw=0,pitch=-(A.NOD+A.REST)):
    g=G(); V=V.copy()
    for s in (1,-1):
        old=g.V; g.V=V; c,R=A.ball(g,s); g.V=old; m=g.on('left_eye' if s>0 else 'right_eye',False); q=A.nod(V[m]-c,pitch) ; ca,sa=np.cos(yaw),np.sin(yaw); q=np.stack([q[:,0]*ca+q[:,2]*sa,q[:,1],-q[:,0]*sa+q[:,2]*ca],1); V[m]=q+c
    return V
if __name__=='__main__':
    import resource; resource.setrlimit(resource.RLIMIT_AS,(9<<30,9<<30))
    g=G(); r=np.random.default_rng(int(sys.argv[1])); n=int(sys.argv[2]); m=ids(); names=('arjun','jiwon','kwame','rosa','samira','tobin'); out=[]; sheet_=[]; TX={k:None for k in names}
    iL=[k for k,s in enumerate(g.en) if s.startswith('left_eye')]; iR=[k for k,s in enumerate(g.en) if s.startswith('right_eye')]; iM=[k for k,s in enumerate(g.en) if s.startswith('lower')]
    for i in range(n):
        c=r.normal(size=m.sum())*.95; ex=np.zeros(len(g.en)); a=r.normal(size=100)*.35; a[:3]+=0; ex[iL]=a; ex[iR]=a+r.normal(size=100)*.1; ex[iM]=r.normal(size=150)*.35*(r.random()<.6)
        V=g.settle(g.V0+np.tensordot(c.astype('f4'),g.B[m],1)+np.tensordot(ex.astype('f4'),g.E,1)); V=eyes_front(V); b=quick(V); n_=names[r.integers(6)]; h=Head(b,FA+n_+'_c.jpg',FA+n_+'_n.jpg'); b.look[1:3]*=.7
        dist=float(np.exp(r.uniform(np.log(.4),np.log(2.)))); yaw,pit=r.normal()*10,r.normal()*6; fov=2*np.degrees(np.arctan(.19/dist)); M,e=view(yaw,pit,dist,fov); S=512; im=b8(srgb(draw(h,M,e,(S,S),light=('neutral','flat','side')[r.integers(3)])[...,:3]*r.uniform(.9,1.5))); q=see.points(im)
        if q is None: print('none',i); continue
        g2c=M@cam0(M,e) if False else None
        h.free()
        out.append(dict(c=c,ex=ex,V=V.astype('f4'),M=M,eye=e,dist=dist,yaw=yaw,pit=pit,P=q[0],size=S,look=fov)); 
        if i%25==0: print(i,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,'MB',flush=True); pickle.dump(out,open(L+'w/synth%s.pkl'%sys.argv[1],'wb'))
        if len(sheet_)<12: sheet_.append(cv2.resize(im,(256,256),interpolation=cv2.INTER_AREA))
    pickle.dump(out,open(L+'w/synth%s.pkl'%sys.argv[1],'wb')); cv2.imwrite(L+'w/synth.jpg',np.vstack([np.hstack(sheet_[:6]),np.hstack(sheet_[6:12])])[...,::-1]); print(len(out))
