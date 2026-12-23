import cv2,numpy as np,json,sys,os
sys.path[:0]=['/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools']; import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad/'; P=json.load(open(S+'refvid/feb21.poses.json')); R=[]; h=int(sys.argv[2]); m=float(sys.argv[3])
for i,k in enumerate(('438','442','444')):
    if sys.argv[1].find(str(i))<0: continue
    c=P[k]; im=cv2.imread(S+'refvid/feb21/f_%04d.jpg'%(int(k)//2+1)); o=cv2.imread(S+'st/r/PH_%d.jpg'%i); T=[]
    for t,dz in ((im,.09),(o,0)):
        px,zz=v.project(np.array([[-47.5,60.95,48.62+dz]]),c,0.); s=t.shape[1]/640; e=m*v.focal(c[5])/zz[0]*s; cx,cy=px[0]*s; T.append(cv2.warpAffine(t,np.array([[h/2/e,0,h/2-cx*h/2/e],[0,h/2/e,h/2-cy*h/2/e]]),(h,h),flags=cv2.INTER_CUBIC))
    R.append(np.hstack(T))
cv2.imwrite('t1.jpg',np.vstack(R),[1,90])
