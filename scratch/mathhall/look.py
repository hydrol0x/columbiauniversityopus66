"""look.py OUT.jpg "name x y z yaw pitch fov roll [preset]" ... : renders cameras at 960x540 with one engine (z < 0: that many metres above the ground)"""
import sys,os,subprocess,cv2,numpy as np
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d68a25ee73d9825'; sys.path.insert(0,R+'/tools'); os.chdir(R)
import video_match as V
V.W,V.H=(int(os.environ.get('RW','960')),int(os.environ.get('RH','540')))
out=os.path.join("/tmp/claude-0/s/948675706019/scratchpad/mathhall",sys.argv[1]); d='/tmp/claude-0/s/948675706019/scratchpad/mathhall/shots'; eng=V.Engine(d,tex=int(os.environ.get('TEX','512')),frames=int(os.environ.get('FR','6'))); T=[]
for a in sys.argv[2:]:
    t=a.split(); n=t[0]; c=[float(q) for q in t[1:8]]; pre=t[8] if len(t)>8 else 'overcast'
    if c[2]<0: v=eng.shot(n,[c[0],c[1],60]+c[3:],pre); c[2]=v.ground-c[2]
    v=eng.shot(n,c,pre); print(n,'ground %.3f'%v.ground,'cam',np.round(c,2)); T.append(v.rgb)
eng.close()
if len(T)>1 and os.environ.get('ROWS'): cv2.imwrite(out,np.vstack(T),[1,92])
else:
    if len(T)%2 and len(T)>1: T.append(T[0]*0)
    cv2.imwrite(out,T[0] if len(T)==1 else np.vstack([np.hstack(T[i:i+2]) for i in range(0,len(T),2)]),[1,92])
