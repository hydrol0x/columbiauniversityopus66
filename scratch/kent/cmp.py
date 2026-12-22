# cmp.py OUT FRAMES sec|name=x,y,z,yaw,pitch[,roll] ...   video | render pairs (custom cameras: render only)
import sys,os,json,cv2,numpy as np
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a19da075aea6dd496'; sys.path.insert(0,R+'/tools'); import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad'; P=json.load(open(R+'/poses_mine.json')); out,fr=sys.argv[1],int(sys.argv[2])
os.makedirs('/tmp/claude-0/s/948675706019/scratchpad/kent/work',exist_ok=True); e=v.Engine(S+'/kent/work',tex=512,frames=fr); I=[]
for k,a in enumerate(sys.argv[3:]):
    if '=' in a: n,c=a.split('='); c=[float(q) for q in c.split(',')]; c=c[:5]+[v.FOV]+(c[5:] or [0]); r=e.shot('s%d'%k,c).rgb; cv2.putText(r,n,(6,20),0,.6,(0,0,255),2); cv2.imwrite(f'{S}/kent/work/{n}.png',r); I.append(r)
    else: r=e.shot('s%d'%k,P[a]).rgb; f=v.undistort(cv2.imread(f'{S}/all/f_{int(a)//2+1:04d}.jpg'),v.FOV,v.K1); cv2.putText(f,a,(6,20),0,.6,(0,0,255),2); cv2.imwrite(f'{S}/kent/work/r{a}.png',r); I+=[f,r]
e.close()
if len(I)%2: I.append(np.zeros_like(I[0]))
cv2.imwrite(out,np.vstack([np.hstack(I[k:k+2]) for k in range(0,len(I),2)]))
