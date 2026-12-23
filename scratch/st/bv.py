"""bv.py : Bellerophon as a volume beside the film at the pictures' own cameras"""
import sys; coarse=float(sys.argv[1]); views=sys.argv[2:]; sys.argv=['x']; sys.path.insert(0,'.')
import stublib, json, cv2, numpy as np, time
import sculptlib as sl; from sculptlib import *
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0'; sys.path[:0]=[W+'/tools']; import video_match as v, b_statues as b
S='/tmp/claude-0/s/948675706019/scratchpad/'; t0=time.time(); g=b.belle_volume(.034*coarse); g.ell((.2,0,-.02),(1.42,1.42,.10),.0); G2=g; g.lo=np.asarray(g.lo); print('volume',round(time.time()-t0,1),g.n)
pos=np.array([158.15,-64.5,57.0]); Rz=rot((0,0,1),-90.); H=800; OFF={'1012':(-.45,.3),'996':(0,0),'994':(0,0)}; m=5.2; ctr=pos+[0,0,3.7]; rows=[]
for q in views:
    n,k=q.split(':')[:2]; c=json.load(open(S+'refvid/%s.poses.json'%n))[k]; im=cv2.imread(S+'refvid/%s/f_%04d.jpg'%(n,int(k)//2+1)); s=im.shape[1]/640
    px,zz=v.project(np.array([ctr]),c); e=m*v.focal(c[5])/zz[0]; u=(np.arange(H)+.5)/H*2-1; U,Y=np.meshgrid(px[0,0]+u*e,px[0,1]+u*e)
    d=v.unproject(np.stack([U.ravel(),Y.ravel()],1),np.ones(H*H),c)-np.array(c[:3]); p,_=v.project(np.array(c[:3])+d,c,v.K1 if n=='tour' else 0.); M=(p*s).astype(np.float32).reshape(H,H,2); f=cv2.remap(im,M[...,0],M[...,1],cv2.INTER_AREA if 0 else cv2.INTER_CUBIC); f=np.clip(255*(f/255.)**.7,0,255).astype(np.uint8); cv2.putText(f,q,(6,20),0,.6,(0,0,255),2)
    d/=np.linalg.norm(d,axis=1,keepdims=True); o=(np.array(c[:3])-pos)@Rz; d=d@Rz; col=np.full((len(d),3),225.); lo,hi=np.asarray(g.lo)+2*g.h,np.asarray(g.lo)+g.h*(np.asarray(g.n)-3); t1,t2=(lo-o)/d,(hi-o)/d; a=np.minimum(t1,t2).max(1); z=np.maximum(t1,t2).min(1); kk=np.nonzero((z>a)&(z>0))[0]; t=np.maximum(a[kk],0); z=z[kk]; F=np.full(len(kk),1.); act=np.ones(len(kk),bool)
    for _ in range(260):
        j=np.nonzero(act)[0]
        if not len(j): break
        s_=g.sample(o+d[kk[j]]*t[j,None]); F[j]=s_; hit=s_<g.h*.15; t[j]=np.where(hit,t[j],t[j]+np.clip(s_*.8,g.h*.3,.3)); act[j]=~hit&(t[j]<z[j])
    ok=F<g.h*.15; k2=kk[ok]; p=o+d[k2]*t[ok][:,None]; N=g.normal(p,g.h*1.1); l=.2+.5*np.clip(N@unit(np.array([-.35,-.45,.80])),0,1)+.35*np.clip(N[:,2]*.5+.5,0,1); col[k2]=np.array([170,175,165.])*l[:,None]
    
    for ii in range(0,H,100): f[:,ii]=f[:,ii]//2; f[ii]=f[ii]//2
    im2=col.reshape(H,H,3).clip(0,255).astype(np.uint8); mk=(col.reshape(H,H,3)[...,0]!=225).astype(np.uint8); ct,_=cv2.findContours(mk,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); f2=f.copy(); cv2.drawContours(f2,ct,-1,(0,255,255),1); rows.append(np.hstack([f2,im2]))
cv2.imwrite('bv.jpg',np.vstack(rows),[1,88]); print('done',round(time.time()-t0,1))
