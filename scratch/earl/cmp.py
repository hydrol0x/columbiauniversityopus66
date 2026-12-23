# cmp.py list OUT SEC... writes the shots list; cmp.py pair DIR OUT SEC [x0 y0 w h] ... pairs of undistorted frame and render at the same scale
import sys, json; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/lewisohn')
from cam import *
P=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2b45d180dbc53719/poses_mine.json'))
a=sys.argv
if a[1]=='list': open(a[2],'w').write(''.join(f"s{s} overcast "+' '.join('%.4f'%v for v in P[s])+'\n' for s in a[3:]))
else:
    s=a[4]; im=undistort(frame(int(s)),4); r=cv2.imread(f'{a[2]}/s{s}.jpg'); r=cv2.resize(r,(2560,1440),interpolation=cv2.INTER_AREA if r.shape[1]>2560 else cv2.INTER_CUBIC); im=cv2.resize(im,(2560,1440)) if im.shape[1]!=2560 else im
    if len(a)>5: x,y,w,h=[int(float(v)*4) for v in a[5:9]]; im=im[y:y+h,x:x+w]; r=r[y:y+h,x:x+w]
    k=950/im.shape[1]; f=lambda q: cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
    A,B=f(im),f(r); cv2.imwrite(a[3],np.hstack([A,B]) if A.shape[0]>A.shape[1]*.62 else np.vstack([A,B]))
