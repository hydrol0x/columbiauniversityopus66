"""cap.py OUTDIR FILM:SEC ...: our render of these views at 4K, one engine for all; run from the work tree through $SLOT (needs video_match)"""
import sys,os; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F,cv2
o=sys.argv[1]; os.makedirs(o,exist_ok=True); F.size(3840,2160); e=F.v.Engine('/tmp/cap%d'%os.getpid(),tex=512 if os.environ.get('T') else 2048,frames=int(os.environ.get('FR','14')))
for q in sys.argv[2:]:
    f,s=F.view(q); F.size(3840,2160); c=F.cam(f,s); r=e.shot('s',c,F.preset(f,s)); cv2.imwrite(f'{o}/{f}_{int(s):04d}.jpg',r.rgb,[1,90]); print(q,[round(t,2) for t in c],flush=True)
e.close()
