# crops.py OUT s,u,v,w ... : film crops side by side
import cv2,numpy as np,sys
R='/tmp/claude-0/s/948675706019/scratchpad/refvid/tour/'; o=[]
for a in sys.argv[2:]:
    s,u,v,w=[int(float(q)) for q in a.split(',')]; i=cv2.imread(R+f'f_{s//2+1:04d}.jpg'); h=int(w*.5625); H,W=i.shape[:2]; y0=min(max(0,v-h//2),H-h); x0=min(max(0,u-w//2),W-w); c=cv2.resize(i[y0:y0+h,x0:x0+w],(960,540),interpolation=cv2.INTER_AREA if w>960 else cv2.INTER_CUBIC); cv2.putText(c,a,(8,24),0,.7,(0,255,255),2); o.append(c)
while len(o)%2: o.append(o[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+2]) for i in range(0,len(o),2)]),[1,90])
