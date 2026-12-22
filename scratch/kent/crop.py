# crop.py OUT scale  sec x0 y0 x1 y1  [sec ...]  stacked
import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad'
out=sys.argv[1]; sc=float(sys.argv[2]); a=sys.argv[3:]; ims=[]
for k in range(0,len(a),5):
    s=int(a[k]); x0,y0,x1,y1=[int(v) for v in a[k+1:k+5]]
    i=cv2.imread(f'{S}/all/f_{s//2+1:04d}.jpg')[y0:y1,x0:x1]; i=cv2.resize(i,None,fx=sc,fy=sc,interpolation=cv2.INTER_LANCZOS4); cv2.putText(i,str(s),(6,22),0,.7,(0,0,255),2); ims.append(i)
W=max(i.shape[1] for i in ims); ims=[cv2.copyMakeBorder(i,0,4,0,W-i.shape[1],cv2.BORDER_CONSTANT) for i in ims]
cv2.imwrite(out,np.vstack(ims))
