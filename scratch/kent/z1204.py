import cv2,sys,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a19da075aea6dd496/tools'); import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad'
s,x0,x1,y0,y1,k,out=int(sys.argv[1]),*map(int,sys.argv[2:7]),sys.argv[7]
f=v.undistort(cv2.imread(f'{S}/all/f_{s//2+1:04d}.jpg'),v.FOV,v.K1); c=cv2.resize(f[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
for x in range((x0+19)//20*20,x1,20): cv2.line(c,((x-x0)*k,0),((x-x0)*k,6),(0,255,255),1); cv2.putText(c,str(x),((x-x0)*k-10,18),0,.4,(0,255,255),1)
for y in range((y0+19)//20*20,y1,20): cv2.line(c,(0,(y-y0)*k),(6,(y-y0)*k),(0,255,255),1); cv2.putText(c,str(y),(8,(y-y0)*k+4),0,.4,(0,255,255),1)
cv2.imwrite(out,c)
