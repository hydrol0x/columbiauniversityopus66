import cv2,numpy as np,json,sys
sys.path[:0]=['/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools','/tmp/claude-0/s/948675706019/scratchpad/st']; import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad/'; out=sys.argv[1]; H=int(sys.argv[2]); m=float(sys.argv[3]); ctr=[float(x) for x in sys.argv[4].split(',')]; R=[]
def und(im,fov):
    w,h=im.shape[1],im.shape[0]; f=v.focal(fov); y,x=np.mgrid[0:h,0:w].astype(np.float32); k=w/640.; p=np.stack([(x/k-320)/f,(y/k-180)/f],-1); q=v.distort(p,v.K1)*f; return cv2.remap(im,((q[...,0]+320)*k).astype(np.float32),((q[...,1]+180)*k).astype(np.float32),cv2.INTER_LINEAR)
for q in sys.argv[5:]:
    n,k=q.split(':'); c=json.load(open(S+'refvid/%s.poses.json'%n))[k]; im=cv2.imread(S+'refvid/%s/f_%04d.jpg'%(n,int(k)//2+1)); im=und(im,c[5]) if n=='tour' else im
    px,zz=v.project(np.array([ctr]),c,0.); s=im.shape[1]/640; e=m*v.focal(c[5])/zz[0]*s; cx,cy=px[0]*s; t=cv2.warpAffine(im,np.array([[H/2/e,0,H/2-cx*H/2/e],[0,H/2/e,H/2-cy*H/2/e]]),(H,H),flags=cv2.INTER_AREA if e*2>H else cv2.INTER_CUBIC); cv2.putText(t,'%s az%.0f d%.0f'%(q,np.degrees(np.arctan2(c[1]-ctr[1],c[0]-ctr[0])),zz[0]),(6,20),0,.6,(0,0,255),2)
    t[H//2-1:H//2+1,:8]=(0,0,255); t[:8,H//2-1:H//2+1]=(0,0,255); R.append(t)
nc=int(np.ceil(np.sqrt(len(R)*1.3))); 
while len(R)%nc: R.append(R[0]*0)
cv2.imwrite(S+'st/%s.jpg'%out,np.vstack([np.hstack(R[i:i+nc]) for i in range(0,len(R),nc)]),[1,88])
