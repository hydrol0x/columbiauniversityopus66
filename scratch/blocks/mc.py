# mc.py PREFIX "name view u v w" ... : film | ours at 4K, all views in ONE renderer (uses film.py; morningside)
import sys,os,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path[:0]=[S,os.getcwd()+'/tools']
import film as F; v=F.v
Q=[a.split() for a in sys.argv[2:]]; F.size(3840,2160); e=None; done={}
for q in Q:
    f,s=F.view(q[1]); u,w0,w=int(q[2]),int(q[3]),int(q[4]); h=w*3//4; x=max(0,min(3840-w,u-w//2)); y=max(0,min(2160-h,w0-h//2)); im=F.film(f,s)
    if q[1] not in done:
        F.size(3840,2160)
        if e is None: e=v.Engine('/tmp/mc%d'%os.getpid(),tex=2048,frames=14)
        done[q[1]]=e.shot('s',F.cam(f,s),F.preset(f,s)).rgb.copy()
    a=np.hstack([im[y:y+h,x:x+w],np.full((h,6,3),255,np.uint8),done[q[1]][y:y+h,x:x+w]]); cv2.imwrite(f'{S}/blocks/k/{sys.argv[1]}{q[0]}.jpg',a,[1,90]); print(q[0],a.shape,flush=True)
if e: e.close()
