import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, cv2, numpy as np
a=F.film('tour','860'); b=F.film('feb21','890')
cv2.imwrite('z11.jpg',np.hstack([a[700:1860,1950:2650],b[0:2160:1,1950:3100][:1160]]))
cv2.imwrite('z12.jpg',cv2.resize(b[:,1900:3840],None,fx=.8,fy=.8,interpolation=cv2.INTER_AREA))
