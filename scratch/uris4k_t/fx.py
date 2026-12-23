# film.py (uses video_match, morningside) with my refitted cameras: same commands; T=1 for quick
import sys,os,json
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film
C=json.load(open(S+'uris4k_t/cams.json')); old=film.cam
film.cam=lambda f,s: C.get(f'{f}:{s}') or old(f,s)
if sys.argv[1]=='crops':                     # crops OUTDIR TAG view,u,v,w[,h] ... : one engine for all
    import cv2,numpy as np
    out,tag=sys.argv[2:4]; e=None; film.size(3840,2160); os.makedirs(out,exist_ok=True); last=None
    for k,a in enumerate(sys.argv[4:]):
        q,*n=a.split(','); f,s=film.view(q); u=film.film(f,s); n=[int(float(t)) for t in n] or [1920,1080,3840]; U,V,w=n[:3]; h=n[3] if len(n)>3 else w*3//4 if w<3840 else 2160; x=min(max(0,U-w//2),3840-w); y=min(max(0,V-h//2),max(0,2160-h))
        film.size(3840,2160); e=e or film.v.Engine(os.environ.get('TMPDIR','/tmp')+'/film%d'%os.getpid(),tex=512 if os.environ.get('T') else 2048,frames=int(os.environ.get('N','8')))
        if last!=q: r=e.shot('s',film.cam(f,s),film.preset(f,s)).rgb; last=q
        p=[u[y:y+h,x:x+w],r[y:y+h,x:x+w]]; m=int(os.environ.get('M','960')); t=m/w; p=[cv2.resize(i,None,fx=t,fy=t,interpolation=cv2.INTER_AREA if t<1 else cv2.INTER_CUBIC) for i in p]; cv2.imwrite(f'{out}/{tag}{k}_{f}{s}.jpg',np.hstack(p) if p[0].shape[1]<=1000 else np.vstack(p),[1,92])
    e.close()
else: film.main(sys.argv[1:])
