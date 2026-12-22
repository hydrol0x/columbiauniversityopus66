# cmp.py OUTPREFIX sec[:preset] ... : one engine run for all, then [frame | render] pairs
import sys,os,json,subprocess,cv2,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/butler')
from und import *
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad09eb5e50d2a1910'; os.chdir(R)
out=sys.argv[1]; P=json.load(open(R+'/poses_mine.json')); D='/tmp/claude-0/s/948675706019/scratchpad/butler/rn'; os.makedirs(D,exist_ok=True); L=[]; S=[]
for a in sys.argv[2:]:
    s,_,pr=a.partition(':')
    if s in P: L.append(f"v{s} {pr or ('overcast' if int(s)<1500 else 'dusk')} "+' '.join('%.4f'%v for v in P[s])); S.append(int(s))
    else: n,c=a.split('=',1); L.append(n+' '+c); S.append(n)
import glob
for q in glob.glob(D+'/*.png')+glob.glob(D+'/*.jpg'): os.remove(q)
open(D+'/list.txt','w').write('\n'.join(L)+'\n')
e=dict(os.environ); r=subprocess.run(['xvfb-run','-a','-s','-screen 0 1280x800x24','./build/morningside','--tex','512','--shots',D+'/list.txt',D,'--size','960','540','--frames',os.environ.get('NF','2')],capture_output=True,text=True,env=e); print('ENGINE EXIT',r.returncode); print(r.stdout[-600:],r.stderr[-900:])
for s in S:
    n=f'v{s}' if isinstance(s,int) else s; f=[q for q in (D+'/'+n+'.png',D+'/'+n+'.jpg') if os.path.exists(q)]
    if not f: print('missing',n); continue
    im=cv2.imread(f[0])
    if isinstance(s,int): a=cv2.resize(vm.undistort(pic(s),vm.FOV,vm.K1),(960,540),interpolation=cv2.INTER_CUBIC); im=np.hstack([a,im])
    cv2.imwrite(f'/tmp/claude-0/s/948675706019/scratchpad/butler/{out}_{n}.jpg',im,[1,92])
