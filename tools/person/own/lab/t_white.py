from rest import *
def whites(s):
    """the white of the eyes, linear, where it can be seen well: the least coloured of the bright places beside the iris; and how surely it is white (its own colour against the skin's)"""
    N=len(s.im); In=lin(s.im/255.); yy,xx=np.mgrid[:N,:N]; q=[]
    for c,ring,lid in ((468,[469,470,471,472],[33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246]),(473,[474,475,476,477],[263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466])):
        u=s.p[c,:2]; r=np.linalg.norm(s.p[ring,:2]-u,axis=1).mean(); m=np.zeros((N,N),np.uint8); cv2.fillConvexPoly(m,cv2.convexHull(s.p[lid,:2].astype('f4')).astype(int),1); m=cv2.erode(m,np.ones((3,3)),iterations=max(1,int(r*.16))); d=np.hypot(xx+.5-u[0],yy+.5-u[1])/r; q.append(In[(d>1.15)&(d<2.6)&(m>0)])
    q=np.concatenate(q)
    if len(q)<20: return None,0
    l=q.mean(1); sat=np.log(np.maximum(q[:,0],1e-3)/np.maximum(q[:,1],1e-3)); k=(l>np.percentile(l,40))&(l<np.percentile(l,95)); k&=sat<=np.percentile(sat[k],50); return np.median(q[k],0),len(q)
if __name__=='__main__':
    for k in range(1,26):
        n='t%02d'%k; s=get(n)
        if s is None: continue
        colour(s,log=lambda *a:0); w,c=whites(s); t=s.tone_seen; bg=lin(s.im/255.)[s.ins>.9]; print(n,'tone lin %.3f sRGB %s'%(t[1],b8(srgb(t)).tolist()),'after',b8(srgb(np.exp(s.t))).tolist(),'| white','none' if w is None else '%s G %.3f skin/white %.2f r/g white %.2f skin %.2f n %d'%(b8(srgb(w)).tolist(),w[1],t[1]/w[1],w[0]/w[1],t[0]/t[1],c),'| picture median %.3f p95 %.3f'%(np.median(bg),np.percentile(bg,95)),flush=True)
