# cmp.py OUT.jpg SECS... : rows of [undistorted frame | render]; two pairs per row
import sys,os,subprocess,json,cv2,numpy as np,glob
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-acf33857333232c13'; sys.path.insert(0,R+'/tools'); import video_match as v
SP='/tmp/claude-0/s/948675706019/scratchpad'; P=json.load(open(R+'/poses_mine.json')); out=sys.argv[1]; secs=[a for a in sys.argv[2:] if not a.startswith('--')]
fr=os.environ.get('FR','6'); size=os.environ.get('SIZE','640x360').split('x'); preset=os.environ.get('PRESET','overcast'); cols=int(os.environ.get('COLS','2'))
d=SP+'/trees/r'; os.makedirs(d,exist_ok=True); L=''.join('s%s %s %.3f %.3f %.3f %.3f %.3f %.2f %.3f\n'%((s,preset)+tuple(P[s])) for s in secs); open(d+'/l.txt','w').write(L)
e=dict(os.environ); r=subprocess.run(['xvfb-run','-a','-s','-screen 0 1280x800x24',os.environ.get('BIN',R+'/build/morningside'),'--tex',os.environ.get('TEX','512'),'--shots',d+'/l.txt',d,'--size',*size,'--frames',fr],capture_output=True,text=True,env=e)
if os.environ.get('DRAWSTATS') or r.returncode: print((r.stderr+r.stdout)[-6000:])
W,H=map(int,size); rows=[]
for s in secs:
    u=v.undistort(cv2.imread(f'{SP}/all/f_{int(s)//2+1:04d}.jpg'),v.FOV,v.K1); u=cv2.resize(u,(W,H),interpolation=cv2.INTER_CUBIC); g=cv2.imread(f'{d}/s{s}.jpg'); cv2.putText(u,s,(6,24),0,.8,(0,0,255),2); rows.append(np.hstack([u,g]))
while len(rows)%cols: rows.append(np.zeros_like(rows[0]))
cv2.imwrite(out,np.vstack([np.hstack(rows[k:k+cols]) for k in range(0,len(rows),cols)]),[1,92])
