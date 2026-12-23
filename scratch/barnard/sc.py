import sys,cv2,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a29814c83781ba031/tools')
import video_match as V
D='/tmp/claude-0/s/948675706019/scratchpad/barnard/'; R=[]; T=[]
for n in ('2282','2299','2316'):
    u=V.undistort(cv2.resize(cv2.imread(D+f'sr{n}.png'),(640,360),interpolation=3),V.FOV,V.K1); r=cv2.resize(cv2.imread(D+f'r/a{n}.jpg'),(640,360),interpolation=3); c,e,dE,S=V.score(u,r); T.append((c,e)); print(n,'colour %.1f structure %.3f'%(c,e)); R.append(np.hstack([u,r]))
print('mean colour %.1f structure %.3f'%tuple(np.mean(T,0))); cv2.imwrite(D+sys.argv[1],np.vstack(R))
