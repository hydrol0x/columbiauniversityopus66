"""m4.py OUTDIR SEC.. : film and our render at 1920x1080 with ids and depth"""
import sys,os,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; O=sys.argv[1]; os.makedirs(O,exist_ok=True); e=None
for s in sys.argv[2:]:
    f,s=F.view('tour:'+s)
    if s not in F.poses(f): print('no pose',s); continue
    u=cv2.resize(F.film(f,s),(1920,1080),interpolation=cv2.INTER_AREA); F.size(1920,1080); e=e or v.Engine('/tmp/m4%d'%os.getpid(),tex=2048,frames=12); r=e.shot('s',F.cam(f,s),F.preset(f,s)); cv2.imwrite(f'{O}/{int(s):04d}.png',np.hstack([u,r.rgb])); np.savez_compressed(f'{O}/{int(s):04d}.npz',id=r.id[...,0],z=(r.z*50).astype(np.uint16)); print(s,end=' ',flush=True)
e.close()
