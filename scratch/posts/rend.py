# rend.py OUT "SEC[:preset][:x,y,z,yaw,pitch,fov,roll]" ... : film above/left, render beside it, one engine run. env N columns of pairs, FR frames, WH
import sys,os,json,subprocess,cv2,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
W0='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad4dcfa6aab18a94c/'; S='/tmp/claude-0/s/948675706019/scratchpad/'; P=json.load(open(W0+'poses_mine.json')); 
if os.path.exists(S+'posts/fix.json'): P.update(json.load(open(S+'posts/fix.json')))
w,h=map(int,os.environ.get('WH','960x540').split('x')); out=S+'posts/rd_'+os.path.basename(sys.argv[1])[:-4]; os.makedirs(out,exist_ok=True); L=[]; T=[]
ex='/tmp/claude-0/s/948675706019/scratchpad/posts/extra_'+os.path.basename(sys.argv[1])[:-4]+'.txt'; import time
for k in range(40):
    if os.path.exists(S+'posts/models_done') and (os.path.exists(S+'posts/build_ok') or sys.argv[1].endswith('r3.jpg')): break
    time.sleep(5)
KEEP=[]
for a in [q for q in sys.argv[2:] if q in KEEP or True]+(open(ex).read().split() if os.path.exists(ex) else []):
    q=a.split(':'); s=q[0]
    if len(q)<3 and s not in P: print('no pose',s); continue
    pr=q[1] if len(q)>1 and q[1] else v.light(s); cam=[float(x) for x in q[2].split(',')] if len(q)>2 else P[s]; T.append((s,cam,len(q)<3)); L.append(f'r{s} {pr} '+' '.join('%.4f'%c for c in cam))
open(out+'/list.txt','w').write('\n'.join(L)+'\n')
for t in T:
    if os.path.exists(f'{out}/r{t[0]}.jpg'): os.remove(f'{out}/r{t[0]}.jpg')
r=subprocess.run(['xvfb-run','-a','-s','-screen 0 1280x800x24',W0+'build/morningside','--tex',os.environ.get('TEX','512'),'--shots',out+'/list.txt',out,'--size',str(w),str(h),'--frames',os.environ.get('FR','10')],capture_output=True,text=True,cwd=W0); open(out+'/log.txt','w').write(r.stdout[-3000:]+r.stderr[-3000:])
def pair():
    I=[]
    for s,cam,film in T:
        r=cv2.imread(f'{out}/r{s}.jpg'); r=np.zeros((h,w,3),np.uint8) if r is None else cv2.resize(r,(w,h))
        if film: f=cv2.imread(S+'all/f_%04d.jpg'%(int(s)//2+1)); f=cv2.resize(v.undistort(f,cam[5],v.K1),(w,h),interpolation=cv2.INTER_CUBIC); r=np.hstack([f,r])
        cv2.putText(r,s,(8,28),0,.9,(0,0,255),2); I.append(r)
    m=max(i.shape[1] for i in I); return np.vstack([np.pad(i,((0,4),(0,m-i.shape[1]),(0,0))) for i in I])
cv2.imwrite(sys.argv[1],pair(),[1,92]); print(sys.argv[1])
