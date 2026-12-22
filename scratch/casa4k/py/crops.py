# crops.py OUTDIR name,view,U,V,W,H[,preset] ... : film | ours at 4K, one engine for all; also OUTDIR/ours/name.png kept for before/after sheets (renders with morningside through video_match)
import sys,os,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
o=sys.argv[1]; os.makedirs(o+'/ours',exist_ok=True); e=None; last=None
for q in sorted(sys.argv[2:],key=lambda q:q.split(',')[1]):
    n,vw,U,V,w,h,*p=q.split(','); U,V,w,h=map(int,(U,V,w,h)); f,s=F.view(vw); u=F.film(f,s); x=min(max(0,U-w//2),3840-w); y=min(max(0,V-h//2),max(0,2160-h)); k=(vw,tuple(p))
    if k!=last: F.size(3840,2160); e=e or v.Engine(os.environ.get('TMPDIR','/tmp')+'/crops%d'%os.getpid(),tex=2048,frames=14); r=e.shot('s',F.cam(f,s),p[0] if p else F.preset(f,s)).rgb; last=k
    a,b=u[y:y+h,x:x+w],r[y:y+h,x:x+w]; cv2.imwrite(f'{o}/ours/{n}.jpg',b,[1,95]); j=np.hstack([a,np.zeros((h,6,3),np.uint8),b]) if w<=1.6*h or w<1000 else np.vstack([a,np.zeros((6,w,3),np.uint8),b]); cv2.imwrite(f'{o}/{n}.jpg',j,[1,92]); print(n,flush=True)
e.close()
