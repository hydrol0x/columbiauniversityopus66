# many.py OUTDIR "name view u v w" ...: film | ours in 4K, one engine for all (uses video_match, morningside)
import sys,os,cv2,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F
O='/tmp/claude-0/s/948675706019/scratchpad/shrubs/'+sys.argv[1]; os.makedirs(O,exist_ok=True)
F.size(3840,2160); F.lens('tour'); e=F.v.Engine(os.environ.get('TMPDIR','/tmp')+'/many%d'%os.getpid(),tex=1024,frames=12); done={}
for a in sys.argv[2:]:
    n,s,U,V,W=a.split(); U,V,W=int(U),int(V),int(W); H=int(W*.75); f,s=F.view('tour:'+s)
    if s not in done:
        i=F.film(f,s); r=e.shot('s',F.cam(f,s),F.preset(f,s)); done={s:(i,r.rgb)}
    i,g=done[s]
    x=max(0,min(3840-W,U-W//2)); y=max(0,min(2160-H,V-H//2)); k=1280/W; cut=lambda q: cv2.resize(q[y:y+H,x:x+W],(1280,960),interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{O}/{n}.jpg',np.hstack([cut(i),cut(g)]),[1,92]); print(n,flush=True)
e.close()
