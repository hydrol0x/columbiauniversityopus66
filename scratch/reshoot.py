"""reshoot.py OUTDIR SEC [SEC..]  - renders solved frames with THIS worktree's build and stores them the way patch.py wants (set FULL=OUTDIR/ afterwards). Run from your worktree, through $SLOT. TEX=2048 FRAMES=8 for close looks."""
import sys,os,cv2,numpy as np,json
sys.path.insert(0,os.getcwd()+'/tools'); import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad/'; K=json.load(open(os.environ.get('POSES',S+'poses_pool.json'))); O=sys.argv[1].rstrip('/')+'/'; os.makedirs(O,exist_ok=True); eng=v.Engine(O+'w',tex=int(os.environ.get('TEX',1024)),frames=int(os.environ.get('FRAMES',5))); sc={}
if os.path.exists(O+'scores.txt'): sc={int(l.split()[0]):l for l in open(O+'scores.txt')}
for s in sys.argv[2:]:
    s=str(int(s)); u=v.undistort(cv2.imread(S+f'all/f_{int(s)//2+1:04d}.jpg'),v.FOV,v.K1); w=eng.shot('s',K[s],v.light(s)); r=w.rgb; c,e,_,_=v.score(u,r); cv2.imwrite(O+f'{int(s):04d}.png',np.hstack([u,r])); np.savez_compressed(O+f'{int(s):04d}.npz',id=w.id,z=np.where(w.z>0,np.clip(w.z*50,0,65535),0).astype(np.uint16)); sc[int(s)]=f'{s} {c:.1f} {e:.3f}\n'; print(sc[int(s)].strip(),flush=True)
eng.close(); open(O+'scores.txt','w').writelines(sc[k] for k in sorted(sc))
