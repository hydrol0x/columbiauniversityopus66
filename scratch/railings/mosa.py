# mosa.py OUT cols cellw FILE:u,v,w ... crops of any image, tiled. A FILM:SEC,U,V,W crop is from the raw 4K film; before:SEC / after:SEC,U,V,W from pair files (4K pixels)
import cv2,sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'
def one(q,cw):
    a,b=q.split(':',1); p=b.split(','); s=int(p[0]); U,V,W=[int(t) for t in p[1:4]]; H=W*3//4
    if len(p)>4: H=int(p[4])
    if a in('tour','feb21','kid','oct23','alumni','drone1','drone2'): i=cv2.imread(f'{S}refvid/{a}/f_{s//2+1:04d}.jpg'); k=i.shape[1]/3840
    else:
        d,f=(a.split('/')+['tour'])[:2]; i=cv2.imread(f'{S}railings/{d}/{f}_{s:04d}.jpg'); i=np.zeros((2160,1920,3),np.uint8) if i is None else i; i=i[i.shape[0]//2:]; k=i.shape[1]/3840
    x=int(min(max(0,U-W/2),3840-W)*k); y=int(min(max(0,V-H/2),2160-H)*k); c=i[y:y+int(H*k),x:x+int(W*k)]
    c=cv2.resize(c,(cw,int(cw*H/W)),interpolation=cv2.INTER_AREA if c.shape[1]>cw else cv2.INTER_CUBIC); cv2.putText(c,q,(5,18),0,.55,(0,0,0),4); cv2.putText(c,q,(5,18),0,.55,(0,255,255),1); return c
o,cols,cw=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); C=[one(q,cw) for q in sys.argv[4:]]; R=[]
for r in range(0,len(C),cols):
    g=C[r:r+cols]; h=max(c.shape[0] for c in g); g=[np.vstack([c,np.zeros((h-c.shape[0],cw,3),np.uint8)]) for c in g]; g+=[np.zeros((h,cw,3),np.uint8)]*(cols-len(g)); R.append(np.hstack(g))
cv2.imwrite(o,np.vstack(R),[1,90])
