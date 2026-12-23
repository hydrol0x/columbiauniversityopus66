# g.py OUT VIEW X0 Y0 W H [SCALE] [STEP]: undistorted 4K crop with pixel rulers
import sys,cv2,numpy as np,os
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); os.chdir('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a402efca4cd167679'); import film as F
o,q=sys.argv[1:3]; x0,y0,w,h=map(int,sys.argv[3:7]); sc=float(sys.argv[7]) if len(sys.argv)>7 else 1; st=int(sys.argv[8]) if len(sys.argv)>8 else 100
f,s=F.view(q); C='/tmp/claude-0/s/948675706019/scratchpad/sipa4k/raw/u_%s_%s.png'%(f,s)
if os.path.exists(C): im=cv2.imread(C)
else: im=F.film(f,s); cv2.imwrite(C,im,[16,1])
c=cv2.resize(im[y0:y0+h,x0:x0+w],None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC if sc>1 else cv2.INTER_AREA)
if st:
    for x in range((x0//st+1)*st,x0+w,st): X=int((x-x0)*sc); cv2.line(c,(X,0),(X,14),(0,0,255),2); cv2.putText(c,str(x),(X+3,13),0,.42,(0,0,0),3); cv2.putText(c,str(x),(X+3,13),0,.42,(0,255,255),1); cv2.line(c,(X,14),(X,c.shape[0]),(0,255,255) if 0 else (90,90,255),1) if len(sys.argv)>9 else None
    for y in range((y0//st+1)*st,y0+h,st): Y=int((y-y0)*sc); cv2.line(c,(0,Y),(14,Y),(0,0,255),2); cv2.putText(c,str(y),(16,Y+4),0,.42,(0,0,0),3); cv2.putText(c,str(y),(16,Y+4),0,.42,(0,255,255),1); cv2.line(c,(14,Y),(c.shape[1],Y),(90,90,255),1) if len(sys.argv)>9 else None
cv2.imwrite(S if 0 else '/tmp/claude-0/s/948675706019/scratchpad/sipa4k/'+o,c,[1,92])
