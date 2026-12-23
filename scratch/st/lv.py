"""lv.py COARSE film:second...: head of the lion as a volume, beside the film"""
import sys; coarse=float(sys.argv[1]); views=sys.argv[2:]; sys.argv=['x']; sys.path.insert(0,'.')
import stublib, json, math, cv2, numpy as np, time
import sculptlib as sl; from sculptlib import *
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0'; sys.path[:0]=[W+'/tools']; import video_match as v, b_statues as b
S='/tmp/claude-0/s/948675706019/scratchpad/'; t0=time.time(); g=b.lion_volume(.0056*coarse,lo=(-.68,-1.54,1.85),hi=(.66,-.25,3.08)); print('volume',round(time.time()-t0,1)); np.savez('lv.npz',f=g.f.astype(np.float16))
pos=np.array([-48.64,60.98,46.25]); Rz=rot((0,0,1),90.); H=560; ctr=(-47.5,60.95,48.6); m=float(__import__("os").environ.get("HALF",".7"))
rows=[]
for q in views:
    n,k=q.split(':')[:2]; c=json.load(open(S+'refvid/%s.poses.json'%n))[k]; im=cv2.imread(S+'refvid/%s/f_%04d.jpg'%(n,int(k)//2+1)); K=v.K1 if n=='tour' else 0.; px,zz=v.project(np.array([ctr]),c,K); s=im.shape[1]/640; e=m*v.focal(c[5])/zz[0]*s; cx,cy=px[0]*s; f=cv2.warpAffine(im,np.array([[H/2/e,0,H/2-cx*H/2/e],[0,H/2/e,H/2-cy*H/2/e]]),(H,H),flags=cv2.INTER_AREA if e*2>H else cv2.INTER_CUBIC); cv2.putText(f,q,(6,20),0,.6,(0,0,255),2)
    h=H*5//8; px,zz=v.project(np.array([ctr]),c); e=m*v.focal(c[5])/zz[0]; u=(np.arange(h)+.5)/h*2-1; U,Y=np.meshgrid(px[0,0]+u*e,px[0,1]+u*e); d=v.unproject(np.stack([U.ravel(),Y.ravel()],1),np.ones(h*h),c)-np.array(c[:3]); d/=np.linalg.norm(d,axis=1,keepdims=True); o=(np.array(c[:3])-pos)@Rz; d=d@Rz
    col=np.full((len(d),3),225.); lo,hi=np.asarray(g.lo)+2*g.h,np.asarray(g.lo)+g.h*(np.asarray(g.n)-3); t1,t2=(lo-o)/d,(hi-o)/d; a=np.minimum(t1,t2).max(1); z=np.maximum(t1,t2).min(1); kk=np.nonzero((z>a)&(z>0))[0]; t=np.maximum(a[kk],0); z=z[kk]; F=np.full(len(kk),1.); act=np.ones(len(kk),bool)
    for _ in range(260):
        j=np.nonzero(act)[0]
        if not len(j): break
        s_=g.sample(o+d[kk[j]]*t[j,None]); F[j]=s_; hit=s_<g.h*.15; t[j]=np.where(hit,t[j],t[j]+np.clip(s_*.8,g.h*.3,.08)); act[j]=~hit&(t[j]<z[j])
    ok=F<g.h*.15; k2=kk[ok]; p=o+d[k2]*t[ok][:,None]; N=g.normal(p,g.h*1.1); l=.25+.55*np.clip(N@unit(np.array([.35,-.45,.80])),0,1)+.25*np.clip(N[:,2]*.5+.5,0,1); H_=b.hollow(p,.012) if 0 else 0; r,_q=b.face_ring(p); base=np.where((r<1)[:,None],np.array([185,200,205.]),np.array([165,150,140.])); col[k2]=base*l[:,None]
    rows.append(np.hstack([f,cv2.resize(col.reshape(h,h,3).clip(0,255).astype(np.uint8),(H,H),interpolation=cv2.INTER_CUBIC)]))
nc=2 if len(rows)>1 else 1
while len(rows)%nc: rows.append(rows[-1]*0)
cv2.imwrite('lv.jpg',np.vstack([np.hstack(rows[i:i+nc]) for i in range(0,len(rows),nc)]),[1,88]); print('done',round(time.time()-t0,1))
