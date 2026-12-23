"""batch crops, one engine (morningside through video_match): b.py OUTDIR name=view,u,v,w[,h[,zoom]] ..."""
import sys,os; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); a=sys.argv[1:]; sys.argv=['film.py']
import film as F, cv2, numpy as np
o=a.pop(0); os.makedirs(o,exist_ok=True); F.size(3840,2160); e=F.v.Engine(os.environ.get('TMPDIR','/tmp')+'/lowb%d'%os.getpid(),tex=512 if os.environ.get('T') else 2048,frames=int(os.environ.get('N','14'))); C={}
for q in a:
    n,r=q.split('='); r=r.split(','); vw=r[0]; f,s=F.view(vw); U,V,w=map(int,r[1:4]); h=int(r[4]) if len(r)>4 else w*3//4; z=float(r[5]) if len(r)>5 else 1
    if vw not in C: C.clear(); u=F.film(f,s); F.size(3840,2160); C[vw]=(u,e.shot('s',F.cam(f,s),F.preset(f,s)).rgb)
    x=min(max(0,U-w//2),3840-w); y=min(max(0,V-h//2),max(0,2160-h)); p=[cv2.resize(i[y:y+h,x:x+w],None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC) for i in C[vw]]
    p[0]=np.pad(p[0],((0,0),(0,6),(0,0))) if w*z<1700 else np.pad(p[0],((0,6),(0,0),(0,0))); cv2.imwrite(f'{o}/{n}.jpg',np.hstack(p) if w*z<1700 else np.vstack(p),[1,93])
e.close()
