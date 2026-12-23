# morningside crops: crops.py OUTDIR view:u:v:w ...   (film | ours each), one engine for all
import sys,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F,cv2,numpy as np; v=F.v
o=sys.argv[1]; os.makedirs(o,exist_ok=True); F.size(3840,2160); e=v.Engine('/tmp/bench%d'%os.getpid(),tex=512 if os.environ.get('T') else 2048,frames=int(os.environ.get('FR','8'))); done={}
for q in sys.argv[2:]:
    f,s,U,V,w=q.split(':'); U,V,w=int(U),int(V),int(w); h=w*5//8
    if (f,s) not in done: F.lens(f); u=F.film(f,s); done[f,s]=(u,e.shot('s',F.cam(f,s),F.preset(f,s)).rgb)
    u,r=done[f,s]; x=min(max(0,U-w//2),3840-w); y=min(max(0,V-h//2),2160-h); a=np.hstack([i[y:y+h,x:x+w] for i in(u,r)]); k=1900/a.shape[1]; a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC if k>1 else cv2.INTER_AREA); cv2.putText(a,q,(8,20),0,.6,(0,0,0),3); cv2.putText(a,q,(8,20),0,.6,(0,255,255),1); cv2.imwrite(f'{o}/{f}_{int(s):04d}_{U}.jpg',a,[1,92])
e.close(); print('ok')
