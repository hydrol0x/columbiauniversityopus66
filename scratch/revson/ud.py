# ud.py OUT.jpg SEC [scale]: undistorted frame large with pixel grid
import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606/tools')
from video_match import *
S='/tmp/claude-0/s/948675706019/scratchpad/'
rows=[]; sc=float(sys.argv[2]); secs=sys.argv[3:]
for s in secs:
    im=undistort(cv2.imread(S+'all/f_%04d.jpg'%(int(s)//2+1)),FOV,K1); im=cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
    for g in range(0,640,40): cv2.line(im,(int(g*sc),0),(int(g*sc),int(360*sc)),(0,255,255),1) if g%80==0 else None; cv2.putText(im,str(g),(int(g*sc)+1,10),0,.35,(0,255,255),1)
    for g in range(0,360,40): cv2.line(im,(0,int(g*sc)),(int(640*sc),int(g*sc)),(0,255,255),1) if g%80==0 else None; cv2.putText(im,str(g),(1,int(g*sc)-1),0,.35,(0,255,255),1)
    cv2.putText(im,s,(int(600*sc),int(350*sc)),0,.6,(0,0,255),2); rows.append(im)
n=2 if len(rows)>1 else 1
while len(rows)%n: rows.append(np.zeros_like(rows[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(rows[i:i+n]) for i in range(0,len(rows),n)]))
