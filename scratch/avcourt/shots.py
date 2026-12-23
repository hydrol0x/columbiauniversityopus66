# shots.py OUTDIR VIEW...: our render at 4K for each view (uses video_match / morningside), film undistorted saved once in $W/film
import sys,os
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); sys.argv0=sys.argv
import film as F, cv2
F.LENS['oct23']=[40,0,0]; import json; OVER=json.load(open(S+'avcourt/over.json')); _p=F.poses; F.poses=lambda f:{**_p(f),**{k.split(':')[1]:c for k,c in OVER.items() if k.split(':')[0]==f}}
v=F.v; o=sys.argv[1]; os.makedirs(o,exist_ok=True); fr=int(os.environ.get('FR','14')); e=None
for q in sys.argv[2:]:
    f,s=F.view(q); F.size(3840,2160); 
    if e is None: e=v.Engine('/tmp/avc%d'%os.getpid(),tex=int(os.environ.get('TX','2048')),frames=fr)
    r=e.shot('s',F.cam(f,s),F.preset(f,s)); cv2.imwrite(f'{o}/{f}_{int(s):04d}.jpg',r.rgb,[1,93])
e.close(); print('done',len(sys.argv)-2)
