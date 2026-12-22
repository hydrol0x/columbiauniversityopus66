# rc.py OUT FILM:SEC U V W [H] ... : raw 4K cut-outs stacked in a row or grid
import cv2,sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad'
def get(q,u,v,w,h=0):
    f,s=q.split(':'); i=cv2.imread(f'{S}/refvid/{f}/f_{int(s)//2+1:04d}.jpg'); k=3840/i.shape[1]
    u,v,w=u/k,v/k,w/k; h=(h/k) or w*.75; x0=int(max(0,min(i.shape[1]-w,u-w/2))); y0=int(max(0,min(i.shape[0]-h,v-h/2))); return i[y0:y0+int(h),x0:x0+int(w)]
a=sys.argv[2:]; n=int(sys.argv[1].split('@')[1]) if '@' in sys.argv[1] else 2; out=sys.argv[1].split('@')[0]; C=[]
k=0
while k<len(a):
    q=a[k]; p=[]; k+=1
    while k<len(a) and ':' not in a[k]: p.append(float(a[k])); k+=1
    c=get(q,*p); W=1900//n; c=cv2.resize(c,(W,int(W*c.shape[0]/c.shape[1])),interpolation=cv2.INTER_AREA if c.shape[1]>W else cv2.INTER_CUBIC); cv2.putText(c,q,(6,24),0,.8,(0,0,0),4); cv2.putText(c,q,(6,24),0,.8,(0,255,255),2); C.append(c)
R=[]
for r in range(0,len(C),n):
    b=C[r:r+n]; h=max(c.shape[0] for c in b); R.append(np.hstack([np.pad(c,((0,h-c.shape[0]),(0,0),(0,0))) for c in b]+[np.zeros((h,1900//n,3),np.uint8)]*(n-len(b))))
cv2.imwrite(out,np.vstack(R),[1,92])
