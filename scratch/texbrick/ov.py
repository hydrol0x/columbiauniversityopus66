# (video_match) ov.py OUTDIR VIEW ... : whole frames, film and ours, 3840 wide jpg each
import sys,os,cv2; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; o=sys.argv[1]; os.makedirs(o,exist_ok=True); e=None
for q in sys.argv[2:]:
    f,s=F.view(q); u=F.film(f,s); F.size(3840,2160); e=e or v.Engine('/tmp/ovb%d'%os.getpid(),tex=2048,frames=14); r=e.shot('s',F.cam(f,s),F.preset(f,s)).rgb; n=f'{o}/{f}_{int(s):04d}'
    if not os.path.exists(n+'_film.jpg'): cv2.imwrite(n+'_film.jpg',u,[1,93])
    cv2.imwrite(n+'.jpg',r,[1,93]); print(q,flush=True)
e.close()
