# multi.py PREFIX name view U V W ... : like film.py crop, all from one run of the renderer (morningside, video_match)
import sys,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F,cv2,numpy as np
v=F.v; P=sys.argv[1]; a=sys.argv[2:]; D='/tmp/claude-0/s/948675706019/scratchpad/tables/'; W0,H0=(int(x) for x in os.environ.get('SZ','3840,2160').split(',')); k=W0/3840; e=None
for i in range(0,len(a),5):
    n,q,U,V,W=a[i],a[i+1],*map(int,a[i+2:i+5]); f,s=F.view(q)
    try: c=F.cam(f,s)
    except SystemExit as x: print(x); continue
    u=F.film(f,s); H=W*3//4; x=max(0,min(3840-W,U-W//2)); y=max(0,min(2160-min(H,2160),V-H//2)); F.size(W0,H0)
    if e is None: e=v.Engine('/tmp/tbm%d'%os.getpid(),tex=int(os.environ.get('TX','2048')),frames=int(os.environ.get('FR','12')))
    r=e.shot(n,c,F.preset(f,s)).rgb; o=r[int(y*k):int((y+H)*k),int(x*k):int((x+W)*k)]; t=u[y:y+H,x:x+W]; w=min(W,1900); h=int(w*t.shape[0]/t.shape[1])
    cv2.imwrite(D+f'{P}_{n}.jpg',np.hstack([cv2.resize(t,(w,h),interpolation=cv2.INTER_AREA),cv2.resize(o,(w,h),interpolation=cv2.INTER_AREA)]),[1,93]); print(n,flush=True)
if e: e.close()
