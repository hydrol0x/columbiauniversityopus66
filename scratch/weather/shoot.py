"""on the rented machine: shoot.py OUT PLACES: only our renders, cut to the places: OUT/NAME.png and NAME.npz (material, distance). The film stays here; compare.py puts them together"""
import sys,os,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
out=sys.argv[1]; os.makedirs(out,exist_ok=True); P=[l.split() for l in open(sys.argv[2]) if l.strip() and l[0]!='#']
for tour in (True,False):
    Q=[p for p in P if p[1].startswith('tour')==tour]
    if not Q: continue
    F.size(3840,2160); F.filmcam('tour' if tour else 'x'); e=v.Engine(os.environ.get('TMPDIR','/tmp')+'/w%d'%os.getpid(),tex=2048,frames=12)
    for p in Q:
        f,s=F.view(p[1]); F.size(3840,2160); U,V,w,h=map(int,p[2:6]); x,y=max(0,U-w//2),max(0,V-h//2); r=e.shot(p[0],F.cam(f,s),F.preset(f,s)); os.remove(f'{e.out}/{p[0]}.msr'); sl=np.s_[y:y+h,x:x+w]
        cv2.imwrite(f'{out}/{p[0]}.png',r.rgb[sl]); np.savez_compressed(f'{out}/{p[0]}.npz',id=(r.id[sl][...,0].astype(int)-1).astype(np.int16),z=r.z[sl].astype(np.float16)); print(p[0],flush=True)
    e.close()
