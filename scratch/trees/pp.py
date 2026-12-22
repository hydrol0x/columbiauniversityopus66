# pp.py OUT SECS... : [frame | quick preview]
import sys,subprocess,json,cv2,numpy as np,os
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-acf33857333232c13'; sys.path.insert(0,R+'/tools'); import video_match as v
T='/tmp/claude-0/s/948675706019/scratchpad/trees/'; P=json.load(open(R+'/poses_mine.json')); S=sys.argv[2:]; os.makedirs(T+'pp',exist_ok=True)
open(T+'pp/l.txt','w').write(''.join('%s %.3f %.3f %.3f %.3f %.3f %.2f %.3f\n'%((s,)+tuple(P[s])) for s in S))
r=subprocess.run([T+'prev',T+'pp/','pose',T+'pp/l.txt'],cwd=R,capture_output=True,text=True); print(r.stderr[-1500:] if r.returncode or os.environ.get('TREESTATS') else '')
o=[]
for s in S: u=v.undistort(cv2.imread(f'{T}../all/f_{int(s)//2+1:04d}.jpg'),v.FOV,v.K1); cv2.putText(u,s,(6,24),0,.8,(0,0,255),2); o.append(np.hstack([u,cv2.imread(f'{T}pp/{s}.jpg')]))
c=int(os.environ.get('COLS','1'))
while len(o)%c: o.append(o[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[k:k+c]) for k in range(0,len(o),c)]),[1,92])
