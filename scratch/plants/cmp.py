# cmp.py OUT TAGS VIEW,U,V,W,H[,scale] ... : film | tag1 | tag2 crops, stacked
import sys,cv2,numpy as np
D='/tmp/claude-0/s/948675706019/scratchpad/plants/r/'; o,tags=sys.argv[1:3]; rows=[]
for q in sys.argv[3:]:
    a=q.split(','); f,s=a[0].split(':'); n=f'{f}_{int(s)//2*2:04d}.jpg'; U,V,W,H=map(int,a[1:5]); k=float(a[5]) if len(a)>5 else 1; x=min(max(0,U-W//2),3840-W); y=min(max(0,V-H//2),2160-H); r=[]
    for t in ['film']+tags.split(','):
        if t=='': continue
        i=cv2.imread(D+t+'/'+n); i=np.zeros((2160,3840,3),np.uint8) if i is None else i; i=i[y:y+H,x:x+W]; r.append(cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC))
    r=np.hstack(r); cv2.putText(r,q,(8,26),0,.7,(0,0,0),4); cv2.putText(r,q,(8,26),0,.7,(0,255,255),1); rows.append(r)
w=max(r.shape[1] for r in rows); cv2.imwrite(o,np.vstack([np.pad(r,((0,6),(0,w-r.shape[1]),(0,0))) for r in rows]),[1,92])
