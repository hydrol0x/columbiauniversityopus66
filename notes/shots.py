# shots.py OUTDIR VIEW... : full 4K renders and film (video_match engine)
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, cv2, os, video_match as v
o=sys.argv[1]; os.makedirs(o,exist_ok=True); e=None
for q in sys.argv[2:]:
    f,s=F.view(q); fn=f'{os.path.dirname(o)}/film/{f}_{s}.jpg'; os.makedirs(os.path.dirname(fn),exist_ok=True)
    if not os.path.exists(fn): cv2.imwrite(fn,F.film(f,s),[1,95])
    F.size(3840,2160); e=e or v.Engine(os.environ.get('TMPDIR','/tmp')+'/pz%d'%os.getpid(),tex=2048,frames=int(os.environ.get('FR','10'))); r=e.shot('s',F.cam(f,s),F.preset(f,s)); cv2.imwrite(f'{o}/{f}_{s}.jpg',r.rgb,[1,95])
e.close()
