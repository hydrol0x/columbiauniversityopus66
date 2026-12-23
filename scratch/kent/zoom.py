# zoom.py OUT FRAMES K sec:x0,x1,y0,y1 ...  video crop over render crop, both enlarged; the render is made at K times the size of the frame
import sys,json,cv2,numpy as np,subprocess,os
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a19da075aea6dd496'; sys.path.insert(0,R+'/tools'); import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad'; P=json.load(open(R+'/poses_mine.json')); out,fr,K=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); I=[]
F={}; J=[]
for a in sys.argv[4:]: s,c=a.split(':'); J.append((s,[int(q) for q in c.split(',')]))
v.W,v.H=int(640*K),int(360*K); e=v.Engine(S+'/kent/work',tex=512,frames=fr)
for s in dict.fromkeys(j[0] for j in J): F[s]=e.shot('z'+s,P[s]).rgb
e.close(); v.W,v.H=640,360
for s,(x0,x1,y0,y1) in J:
    f=v.undistort(cv2.imread(f'{S}/all/f_{int(s)//2+1:04d}.jpg'),v.FOV,v.K1); w=960; h=int(w*(y1-y0)/(x1-x0)); r=F[s]
    a=cv2.resize(f[y0:y1,x0:x1],(w,h),interpolation=cv2.INTER_CUBIC); b=cv2.resize(r[int(y0*K):int(y1*K),int(x0*K):int(x1*K)],(w,h),interpolation=cv2.INTER_AREA if K>3 else cv2.INTER_CUBIC); cv2.putText(a,s,(6,24),0,.8,(0,0,255),2); I.append(np.hstack([a,b]))
cv2.imwrite(out,np.vstack(I))
