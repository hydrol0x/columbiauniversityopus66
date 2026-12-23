"""(uses video_match) renders with my own cameras. mf.py shoot TAG W KEY...   (run through slot; from the work tree)   -> o_TAG_KEY.jpg
   mf.py cmp OUT KEY U V W [TAG ...]    film | tag | tag at the same crop (4K pixels), each 900 wide"""
import sys,os,cv2,numpy as np
D='/tmp/claude-0/s/948675706019/scratchpad/pupin4k/'; sys.path[:0]=[D,D+'..']
import cam as C
def kn(k): return k.replace(':','_')
if sys.argv[1]=='shoot':
    import film as F
    tag,w=sys.argv[2],int(sys.argv[3]); h=w*9//16; F.size(w,h); v=F.v; ks=sys.argv[4:]
    e=v.Engine(os.environ.get('TMPDIR','/tmp')+'/pf%d'%os.getpid(),tex=2048,frames=14)
    for k in ks:
        f,n=k.split(':'); p=list(C.cam(k)); s=str(2*(int(n)-1)); pr='overcast' if f!='tour' else F.preset('tour',s); r=e.shot('s'+kn(k),p,pr).rgb; cv2.imwrite(D+f'o_{tag}_{kn(k)}.jpg',r,[1,93]); print(k,'ok',flush=True)
    e.close()
else:
    o,k,u,v0,w=sys.argv[2],sys.argv[3],*map(int,sys.argv[4:7]); h=int(w*float(os.environ.get('ASP','.75'))); ims=[C.img(k)]+[cv2.imread(D+f'o_{t}_{kn(k)}.jpg') for t in sys.argv[7:]]; out=[]
    for i in ims:
        if i.shape[1]!=3840: i=cv2.resize(i,(3840,2160),interpolation=cv2.INTER_CUBIC)
        q=cv2.copyMakeBorder(i,2000,2000,2000,2000,cv2.BORDER_CONSTANT)[2000+v0-h//2:2000+v0+h//2,2000+u-w//2:2000+u+w//2]; out.append(cv2.resize(q,(900,int(900*h/w)),interpolation=cv2.INTER_AREA if w>900 else cv2.INTER_CUBIC)); out.append(np.zeros((out[-1].shape[0],8,3),np.uint8))
    cv2.imwrite(D+o,np.hstack(out[:-1]),[1,92])
