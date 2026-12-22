# cmp.py OUT.jpg [crop x0,y0,x1,y1 in 1280x720] NAME... : footage still over render at fitted cameras
import sys,json,os,cv2,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2fec38c7c6864e24/tools'); import video_match as v
P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/pupin/cams.json')); S='/tmp/claude-0/s/948675706019/scratchpad/pupin/'
v.W,v.H=1280,720; eng=v.Engine('/tmp/claude-0/s/948675706019/scratchpad/pupin/vm%d'%os.getpid(),tex=1024,frames=10)
for n in sys.argv[1:]:
    cam=P[n]; w=eng.shot('s',cam,'dusk' if n.endswith('dusk') else 'overcast'); r=w.rgb; cv2.imwrite(S+'r_%s.png'%n,r); np.save(S+'z_%s.npy'%n,w.z.astype(np.float32)); np.save(S+'id_%s.npy'%n,w.id)
    f=S+'sr%s.png'%n
    if os.path.exists(f): a=cv2.resize(cv2.imread(f),(1280,720),interpolation=cv2.INTER_AREA); u=v.undistort(a,v.FOV,v.K1); cv2.imwrite(S+'u_%s.png'%n,u); cv2.imwrite(S+'c_%s.jpg'%n,np.vstack([u,r]))
    else: cv2.imwrite(S+'c_%s.jpg'%n,r)
eng.close()
