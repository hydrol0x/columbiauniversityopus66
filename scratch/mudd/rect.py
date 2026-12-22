# rect.py OUT SEC ox oy yawdeg x0 x1 z0 z1 ppm [grid]: straightens the wall whose left end (seen from outside) is ox,oy and which runs along yaw
import sys,json,math,cv2,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a93131d3671b32d75/tools'); import video_match as V
A=sys.argv; out,s=A[1],A[2]; ox,oy,yw,x0,x1,z0,z1,ppm=map(float,A[3:11]); g=float(A[11]) if len(A)>11 else 1
cam=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a93131d3671b32d75/poses_mine.json'))[s]
im=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1)); im=cv2.resize(im,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)
w,h=int((x1-x0)*ppm),int((z1-z0)*ppm); u,v=np.meshgrid(x0+(np.arange(w)+.5)/ppm,z1-(np.arange(h)+.5)/ppm); a=math.radians(yw)
P=np.stack([ox+u*math.cos(a),oy+u*math.sin(a),v],-1).reshape(-1,3); q,z=V.project(P,np.array(cam),V.K1); q=q.reshape(h,w,2).astype(np.float32); q[(z<.3).reshape(h,w)]=-1e4
r=cv2.remap(im,q[...,0]*4+1.5,q[...,1]*4+1.5,cv2.INTER_LINEAR)
if g>0:
    for x in np.arange(math.ceil(x0/g)*g,x1,g): X=int((x-x0)*ppm); cv2.line(r,(X,0),(X,h if round(x/g)%5==0 else 8),(0,255,255),1); cv2.putText(r,'%g'%x,(X+2,20),0,.4,(0,255,0),1)
    for y in np.arange(math.ceil(z0/g)*g,z1,g): Y=int((z1-y)*ppm); cv2.line(r,(0,Y),(w if round(y/g)%5==0 else 10,Y),(0,255,255),1); cv2.putText(r,'%g'%y,(12,Y+4),0,.4,(0,255,0),1)
cv2.imwrite(out,r)
