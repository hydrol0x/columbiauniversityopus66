# crp.py OUT S x0 y0 x1 y1 [S x0 y0 x1 y1 ...]: enlarged pieces of undistorted frames with a pixel ruler
import sys,cv2,numpy as np
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-acf33857333232c13'; sys.path.insert(0,R+'/tools'); import video_match as v
a=sys.argv[2:]; o=[]
for k in range(0,len(a),5):
    s=int(a[k]); x0,y0,x1,y1=map(int,a[k+1:k+5]); u=v.undistort(cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(s//2+1)),v.FOV,v.K1); q=1500/(x1-x0); c=cv2.resize(u[y0:y1,x0:x1],None,fx=q,fy=q,interpolation=cv2.INTER_CUBIC)
    for x in range((x0//20+1)*20,x1,20): cv2.line(c,(int((x-x0)*q),0),(int((x-x0)*q),8 if x%100 else 24),(0,0,255),2); cv2.putText(c,str(x),(int((x-x0)*q)+2,20),0,.45,(0,0,255),1)
    cv2.putText(c,str(s),(8,50),0,1,(0,0,255),2); o.append(c)
cv2.imwrite(sys.argv[1],np.vstack(o))
