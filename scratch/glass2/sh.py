# render the comparison views at once: sh.py OUTDIR VIEW... (1920x1080 png, film's own camera)
import sys,os,cv2,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); a=sys.argv[1:]; sys.argv=[sys.argv[0]]
import film as F
o=a.pop(0); os.makedirs(o,exist_ok=True); W,H=(3840,2160) if os.environ.get('BIG') else (1920,1080); e=None; last=None
for q in a:
    f,s=F.view(q); F.size(W,H); k=f=='tour'
    if e is None or k!=last:
        if e: e.close()
        F.filmcam(f); e=F.v.Engine(os.environ.get('TMPDIR','/tmp')+'/gl%d'%os.getpid(),tex=1024,frames=int(os.environ.get('FR','14')))
    last=k; F.lens(f); F.size(W,H); r=e.shot('s',F.cam(f,s),F.preset(f,s)).rgb; cv2.imwrite(f'{o}/{f}_{int(s):04d}.png',r)
e.close()
