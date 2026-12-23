# quick look at a volume from the directions of the film, beside its frames (cameras of tools/video_match.py)
import sys; sys.argv=['x']; sys.path.insert(0,'.')
import stublib
from stublib import *
import math,importlib,cv2,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools/blender')
import b_statues as b
A=np.array
def shade(G,az,D,W=230,m=3.6,zc=1.0,el=0.):
    a=math.radians(az); d=np.array([math.cos(a),math.sin(a),0]); r=np.array([math.sin(a),-math.cos(a),0]); u=(np.arange(W)+.5-W/2)/W*m; U,Z=np.meshgrid(u,zc-u); n=U.size; hit=np.full(n,np.nan); 
    act=np.ones(n,bool); f0=None
    for t in np.arange(-1.6,1.6,G.h*.7):
        s=1+t/D; P=(U.ravel()*s)[:,None]*r+t*d; P[:,2]=Z.ravel()*s+b.Z0; i=np.nonzero(act)[0]; q=P[i]; ok=((q>G.lo+G.h)&(q<G.lo+G.h*(G.n-2))).all(1); v=np.full(len(i),1.); v[ok]=G.sample(q[ok]); h=v<0; hit[i[h]]=t; act[i[h]]=False
    im=np.full((n,3),235.); g=~np.isnan(hit); t=hit[g]; s=1+t/D; P=(U.ravel()[g]*s)[:,None]*r+t[:,None]*d; P[:,2]=Z.ravel()[g]*s+b.Z0; N=G.normal(P,.02); up=N[:,2]; l=.42+.42*up+.16*np.clip(-(N@d),0,1); c=np.where((up>-.02)[:,None],A([150,175,110.]),A([75,70,66.])); im[g]=c*np.clip(l,.08,1.2)[:,None]*1.25; return im.reshape(W,W,3).clip(0,255).astype(np.uint8)
if __name__=='__main__':
    import moc
    import sys as _s; G=b.points_volume(.042); G.f=b.redist(G.f,G.h); o=[]; NM=('956','992','1008','1076','1146','1138')
    for k,n in enumerate(NM):
        az,D,c,s,y0,q=b.POINTS[k]; s=(y0-min(p[1] for p in q))/1.95
        if n=='1076': moc.T=np.array([141.4,-18.5,50.])
        else: moc.T=np.array([140.4,-19.,50.])
        t,_,_=moc.crop(n); q=np.array(q); M=np.array([[700/3.6/s,0,350-c*700/3.6/s],[0,700/3.6/s,350+1.0*700/3.6-y0*700/3.6/s]]); t=cv2.warpAffine(t,M,(700,700)); qq=(q@M[:,:2].T+M[:,2]).astype(np.int32); r=cv2.resize(shade(G,az,D),(700,700)); cv2.polylines(r,[qq],True,(0,0,255),1,cv2.LINE_AA); cv2.putText(t,n,(5,20),0,.7,(0,0,255),2); o.append(np.vstack([t[40:640],r[40:640]]))
    cv2.imwrite('pv.jpg',np.vstack([np.hstack(o[:3]),np.hstack(o[3:])]),[1,85])
