# cmp.py OUTDIR SEC|name:x,y,z,yaw,pitch,fov ...   footage beside render, 960x540 each; free views alone
import sys,os,json,cv2,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a09b1d61d39706694/tools'); import video_match as v
out=sys.argv[1]; os.makedirs(out,exist_ok=True); K=json.load(open(os.environ['POSES'])); F=os.environ['FRAMES']; W0,H0=960,540
pics={}
for s in sys.argv[2:]:
    if ':' not in s: pics[s]=cv2.resize(v.undistort(cv2.imread(f'{F}/f_{int(s)//2+1:04d}.jpg'),v.FOV,v.K1),(W0,H0),interpolation=cv2.INTER_CUBIC)
v.W,v.H=W0,H0; e=v.Engine(out+'/w',tex=512,frames=6)
for s in sys.argv[2:]:
    if ':' in s: n,q=s.split(':'); q=[float(t) for t in q.split(',')]; r=e.shot('s',q+[0.]*(7-len(q))).rgb; cv2.imwrite(f'{out}/{n}.jpg',r); continue
    r=e.shot('s',K[s]).rgb; cv2.imwrite(f'{out}/{s}.jpg',np.hstack([pics[s],r]))
e.close()
