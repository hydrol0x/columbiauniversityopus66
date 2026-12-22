"""rn.py TAG SEC[:preset] ...   renders solved poses (or name=x,y,z,yaw,pitch) and writes TAG_SEC.jpg = frame over render"""
import sys,json,subprocess,os,cv2,numpy as np
D='/tmp/claude-0/s/948675706019/scratchpad/dodge'; R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a3012a63aedbac5f7'
def lens(im,wide,fov=55.5,K1=-.08,K2=.01):
    # im: 960x540 render at fov `wide`; returns the picture the video's lens would give at `fov`
    h,w=im.shape[:2]; f0=h/2/np.tan(np.radians(VF(fov)/2)); f1=h/2/np.tan(np.radians(VF(wide)/2))
    u,v=np.meshgrid((np.arange(w)+.5-w/2)/f0,(np.arange(h)+.5-h/2)/f0); rd=np.hypot(u,v); r=rd.copy()
    for _ in range(12): r=rd/(1+K1*r*r+K2*r**4)
    k=np.where(rd>1e-9,r/np.maximum(rd,1e-9),1); return cv2.remap(im,(u*k*f1+w/2-.5).astype(np.float32),(v*k*f1+h/2-.5).astype(np.float32),cv2.INTER_LINEAR)
VF=lambda f:f
WIDE=62.
P=json.load(open(D+'/poses_dodge.json')); tag=sys.argv[1]; L=[]; T=os.environ.get('TEX','512'); FR=os.environ.get('FR','6')
for a in sys.argv[2:]:
    a,_,pre=a.partition(':'); pre=pre or 'overcast'
    if '=' in a: n,v=a.split('='); c=[float(q) for q in v.split(',')]; c+= [55.5,0][len(c)-5:] if len(c)<7 else []
    else: n=a; c=P[a]
    L.append((n,pre,c))
os.makedirs(D+'/rr',exist_ok=True); open(D+f'/rr/{tag}.txt','w').write(''.join(f"{tag}_{n} {p} "+' '.join('%.4f'%v for v in (c[:5]+[WIDE]+c[6:] if n.isdigit() else c))+'\n' for n,p,c in L))
r=subprocess.run(['/tmp/claude-0/s/948675706019/scratchpad/slot','xvfb-run','-a','-s','-screen 0 1280x800x24',R+'/build/morningside','--tex',T,'--shots',D+f'/rr/{tag}.txt',D+'/rr','--size','960','540','--frames',FR],cwd=R,capture_output=True,text=True); print('\n'.join(l for l in (r.stdout+r.stderr).split('\n') if 'occluder' in l or 'static ' in l[:8] or 'ault' in l or 'no proto' in l),r.returncode)
for n,p,c in L:
    f=f'{D}/rr/{tag}_{n}.jpg'
    if not os.path.exists(f): print('missing',f); continue
    im=cv2.imread(f); im=lens(im,WIDE) if n.isdigit() else im
    if n.isdigit(): fr=cv2.resize(cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/all/f_{int(n)//2+1:04d}.jpg'),(960,540),interpolation=cv2.INTER_CUBIC); im=np.vstack([fr,im])
    cv2.imwrite(f'{D}/{tag}_{n}.jpg',im,[1,90])
