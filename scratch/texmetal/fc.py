# fc.py OUTDIR name:view:sec:u:v:w:h ... : like film.py crop, but one morningside engine for all of them; saves film (n_f.png), ours (n_o.png) and both (n.jpg)
import sys,os; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path.insert(0,S)
import film as F,cv2,numpy as np; v=F.v; O=sys.argv[1]; os.makedirs(O,exist_ok=True); F.size(3840,2160); e=None; cache={}
for q in sorted(sys.argv[2:],key=lambda t:t.split(':')[1:3]):
    n,f,s,U,V,w,h=q.split(':'); U,V,w,h=map(int,(U,V,w,h)); f,s=F.view(f+':'+s)
    if s not in F.poses(f): print(n,'no camera'); continue
    u=F.film(f,s); F.size(3840,2160)
    if (f,s) not in cache:
        e=e or v.Engine(os.environ.get('TMPDIR','/tmp')+'/fc%d'%os.getpid(),tex=2048,frames=12); cache={(f,s):e.shot('s',F.cam(f,s),F.preset(f,s)).rgb.copy()}
    r=cache[f,s]; x=min(max(0,U-w//2),3840-w); y=min(max(0,V-h//2),2160-h); a,b=u[y:y+h,x:x+w],r[y:y+h,x:x+w]; cv2.imwrite(f'{O}/{n}.jpg',np.hstack([a,b]),[1,93]); m=lambda i:np.median(i.reshape(-1,3),0)[::-1].astype(int).tolist(); print(n,'film',m(a),'ours',m(b),flush=True)
if e: e.close()
