# cr2.py OUT film:sec,u,v,w ...
import cv2,numpy as np,sys
R='/tmp/claude-0/s/948675706019/scratchpad/refvid/'; o=[]
for a in sys.argv[2:]:
    q=a.split(','); f,s=q[0].split(':'); i=cv2.imread(R+f+f'/f_{int(s)//2+1:04d}.jpg'); H,W=i.shape[:2]; k=W/3840
    u,v,w=[int(float(x)*k) for x in q[1:]]; h=int(w*.5625); y0=min(max(0,v-h//2),H-h); x0=min(max(0,u-w//2),W-w); c=cv2.resize(i[y0:y0+h,x0:x0+w],(960,540),interpolation=cv2.INTER_AREA if w>960 else cv2.INTER_CUBIC); cv2.putText(c,a+f' [{W}]',(8,24),0,.6,(0,255,255),2); o.append(c)
while len(o)%2: o.append(o[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+2]) for i in range(0,len(o),2)]),[1,90])
