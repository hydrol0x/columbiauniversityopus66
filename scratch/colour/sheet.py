# sheet.py DIR W names...: crops (film | ours) at equal exposure and one white balance (log mean) two in a row
import sys,cv2,numpy as np
d,W=sys.argv[1],int(sys.argv[2]); R=[]
for n in sys.argv[3:]:
    i=cv2.imread(f'{d}/{n}.jpg'); h,w=i.shape[:2]; v=w/h<2.4 and h>w*.95 or (w/h<2.0 and h/2/w<.8)
    a,b=(i[:h//2],i[h//2:]) if v else (i[:,:w//2],i[:,w//2:]); s=W/a.shape[1]; a,b=[cv2.resize(q,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) for q in (a,b)]
    A,B=[(q.astype(np.float32)/255)**2.2 for q in (a,b)]; k=(a.max(-1)<225)&(b.max(-1)<225)&(a.max(-1)>8)&(b.max(-1)>8); g=np.exp(np.mean(np.log(A[k]+1e-3))-np.mean(np.log(B[k]+1e-3))); c=(np.clip(B*g,0,1)**(1/2.2)*255).astype(np.uint8); a=a.copy(); cv2.putText(a,'%s x%.2f'%(n,g),(6,22),0,.6,(0,255,255),2); R.append(np.hstack([a,c]))
cv2.imwrite(d+'/v.jpg',np.vstack(R),[1,88]); print([r.shape for r in R])
