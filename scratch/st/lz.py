import sys,json,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path[:0]=['/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools']
import video_match as v
R=[]; NC=2
for q in sys.argv[2:]:
    n,k,m=q.split(':'); m=float(m); P=json.load(open(S+'refvid/%s.poses.json'%n)); c=P[k]; im=cv2.imread(S+'refvid/%s/f_%04d.jpg'%(n,int(k)//2+1)); s=im.shape[1]/640
    px,z=v.project(np.array([[-48.69,61.40,47.6]]),c,v.K1 if n=="tour" else 0.); e=m*v.focal(c[5])/z[0]; x0,y0=px[0][0]-e,px[0][1]-e*.75; h=int(__import__("os").environ.get("H","620")); f=h/(2*e); M=np.array([[f/s,0,-x0*f],[0,f/s,-y0*f]]); o=cv2.warpAffine(im,M,(h,int(h*.75)),flags=cv2.INTER_AREA if f<s else cv2.INTER_CUBIC)
    st=max(1,int(round(2*e/12)));
    for g in range(int(x0)//st*st,int(x0+2*e)+1,st): X=int((g-x0)*f); cv2.line(o,(X,0),(X,6),(0,255,255),1); cv2.putText(o,str(g),(X+1,16),0,.33,(0,0,255),1); cv2.line(o,(X,0),(X,h),(0,255,255),1) if g%(st*2)==0 else 0
    for g in range(int(y0)//st*st,int(y0+1.5*e)+1,st): Y=int((g-y0)*f); cv2.putText(o,str(g),(1,Y+4),0,.33,(0,0,255),1); cv2.line(o,(0,Y),(h,Y),(0,255,255),1)
    print(q,x0,y0,f); cv2.putText(o,q,(30,40),0,.6,(0,0,255),2); R.append(o)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+NC]) for i in range(0,len(R),NC)]),[1,90]); print(im.shape)
