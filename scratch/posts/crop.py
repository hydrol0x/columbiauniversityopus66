# crop.py OUT scale "SEC x0 y0 x1 y1" ... : enlarged crops side by side
import sys,cv2,numpy as np
F='/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'
out=sys.argv[1]; H=int(sys.argv[2]); ims=[]
for a in sys.argv[3:]:
    v=a.split(); s=int(v[0]); im=cv2.imread(F%(s//2+1)); x0,y0,x1,y1=map(int,v[1:5]) if len(v)>4 else (0,0,640,360)
    c=im[max(y0,0):y1,max(x0,0):x1]; k=H/c.shape[0]; c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4); cv2.putText(c,str(s),(4,18),0,.6,(0,255,255),2); ims.append(c); ims.append(np.zeros((H,4,3),np.uint8))
W=1900; rows=[[]]; w=0
for i in ims:
    if w+i.shape[1]>W and rows[-1]: rows.append([]); w=0
    rows[-1].append(i); w+=i.shape[1]
R=[np.hstack(r) for r in rows]; W=max(r.shape[1] for r in R); R=[cv2.copyMakeBorder(r,0,4,0,W-r.shape[1],cv2.BORDER_CONSTANT) for r in R]
cv2.imwrite(out,np.vstack(R),[1,92])
