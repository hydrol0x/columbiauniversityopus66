"""mf.py OUTDIR [W] VIEW ... : ours at W pixels (default 3840) as OUTDIR/FILM_SEC.jpg; the film beside it in markings/film/ (once). morningside"""
import sys,os,cv2,json
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
a=sys.argv[1:]; O=a.pop(0); W=int(a.pop(0)) if a[0].isdigit() else 3840; os.makedirs(O,exist_ok=True); os.makedirs(S+'markings/film',exist_ok=True); e=None
for q in a:
    try: c=None; f,s=F.view(q); c=F.cam(f,s)
    except SystemExit as x: print(q,x)
    if c is None: continue
    p=f'{F.REF}{f}/f_{int(s)//2+1:04d}.jpg'; o=S+f'markings/film/{f}_{int(s):04d}.jpg'
    if not os.path.exists(o):
        if not os.path.exists(p): p=S+f'all/f_{int(s)//2+1:04d}.jpg'
        i=cv2.imread(p); F.size(3840,2160); i=i if i.shape[1]==3840 else cv2.resize(i,(3840,2160),interpolation=cv2.INTER_CUBIC); cv2.imwrite(o,v.undistort(i,v.FOV,v.K1),[1,90])
    F.size(W,W*9//16); e=e or v.Engine(os.environ.get('TMPDIR','/tmp')+'/mf%d'%os.getpid(),tex=int(os.environ.get('TEX','2048')),frames=int(os.environ.get('FR','14'))); r=e.shot('s',c,F.preset(f,s)).rgb; cv2.imwrite(f'{O}/{f}_{int(s):04d}.jpg',r,[1,90])
if e: e.close()
