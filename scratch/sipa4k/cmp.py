# cmp.py OUTDIR VIEW[@U,V,W,H] ... : film | ours with my refined cameras; without a window: 1920x1080 pairs, with one: 4K cut-outs side by side
import sys,os,json,cv2,numpy as np
W=os.getcwd(); sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, video_match as v
B=json.load(open(F.S+'sipa4k/ba.json'))['c'] if not os.environ.get('RAWCAM') else {}
def cam(q):
    f,s=F.view(q); k=f+':'+s
    return B[k] if k in B else F.cam(f,s)
def film(q):
    f,s=F.view(q); C=F.S+'sipa4k/raw/u_%s_%s.png'%(f,s)
    return cv2.imread(C) if os.path.exists(C) else F.film(f,s)
o=sys.argv[1]; os.makedirs(o,exist_ok=True); J={}
for a in sys.argv[2:]:
    q,_,r=a.partition('@'); J.setdefault(q,[]).append([int(float(t)) for t in r.split(',')] if r else None)
BIG=any(any(R) for R in J.values()); F.size(*((3840,2160) if BIG else (1920,1080)))
e=v.Engine(os.environ.get('TMPDIR','/tmp')+'/cmp%d'%os.getpid(),tex=512 if os.environ.get('T') else 2048,frames=14)
for q,R in J.items():
    f,s=F.view(q); F.size(*((3840,2160) if BIG else (1920,1080))); r=e.shot('s',cam(q),F.preset(f,s)).rgb; F.size(3840,2160); u=film(q)
    for k,w in enumerate(R):
        n='%s/%s_%04d%s.jpg'%(o,f,int(s),'' if w is None else '_%d_%d'%(w[0],w[1]))
        if w is None: a,b=[cv2.resize(i,(1920,1080),interpolation=cv2.INTER_AREA) for i in (u,r)]; p=np.vstack([a,b])
        else: x,y,W_,H=w; a,b=u[y:y+H,x:x+W_],r[y:y+H,x:x+W_]; p=np.hstack([a,np.zeros((H,6,3),np.uint8),b]) if W_<1.6*H else np.vstack([a,np.zeros((6,W_,3),np.uint8),b])
        cv2.imwrite(n,p,[1,92]); print(n,p.shape)
e.close()
