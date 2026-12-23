# pz.py OUT file,x,y,w ... crops (in 1920 px) of pairs, film | ours, w wide, 16:9
import cv2,numpy as np,sys
o=[]
for a in sys.argv[2:]:
    f,x,y,w=a.split(','); x,y,w=int(x),int(y),int(w); h=int(w*.5625); i=cv2.imread(f); H=i.shape[0]//2; x0=min(max(0,x-w//2),1920-w); y0=min(max(0,y-h//2),H-h)
    o.append(np.hstack([cv2.resize(p[y0:y0+h,x0:x0+w],(960,540),interpolation=cv2.INTER_CUBIC) for p in (i[:H],i[H:])])); cv2.putText(o[-1],a,(8,530),0,.6,(0,255,255),2)
cv2.imwrite(sys.argv[1],np.vstack(o),[1,90])
