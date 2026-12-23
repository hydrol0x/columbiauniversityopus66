import sys,os,cv2,numpy as np
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d68a25ee73d9825'; sys.path.insert(0,R+'/tools'); import video_match as V
M='/tmp/claude-0/s/948675706019/scratchpad/mathhall/'; cam=[-163.94,38.93,42.52,-32.37,13.15,49.2,-.98]
lin=lambda a: np.where(a/255.<.04045,a/255./12.92,((a/255.+.055)/1.055)**2.4)
N=sys.argv[1]; cam={'v2344':cam,'v412':[-35.27,37.12,47.09,196.19,8.6,55.5,-.66]}[N]; v=V.read(M+'shots/'+N); r=v.rgb; h,w=r.shape[:2]; V.W,V.H=640,360; a=V.undistort(cv2.imread(M+'v/'+{'v2344':'a_011.png','v412':'l_025.png'}[N]),cam[5],V.K1); a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA); V.W,V.H=w,h
y,x=np.mgrid[0:h,0:w]; P=V.unproject(np.stack([x.ravel()+.5,y.ravel()+.5],1),v.z.ravel(),cam).reshape(h,w,3); m=(P[...,0]>-118.6)&(P[...,0]<-97.5)&(P[...,1]>17)&(P[...,1]<64.2)&(P[...,2]>41)
o=r.copy()//2; col={}
for q in np.unique(v.id[...,0][m]):
    k=m&(v.id[...,0]==q); k=cv2.erode(k.astype(np.uint8),np.ones((3,3)))>0
    if k.sum()<150: continue
    A=np.median(lin(a[k][:,::-1].astype(float)),0); B=np.median(lin(r[k][:,::-1].astype(float)),0); c=np.random.RandomState(int(q)).randint(60,255,3); o[k]=c; col[int(q)]=c[::-1]
    Z=P[k]; print(q,k.sum(),'z %.1f..%.1f'%tuple(np.percentile(Z[:,2],[5,95])),'video',A.round(3),'render',B.round(3),'ratio',(A/B).round(2),'colour',c[::-1])
cv2.imwrite(M+'t6.jpg',np.hstack([a,o]))
