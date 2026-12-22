import cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
L=[('k0 torches','oct23',2078,680,2060,300),('k0 tour','tour',150,1958,2056,140),('k2 owl','oct23',2076,212,1760,280),('k4','oct23',2076,1310,1480,170),('k4 oct2066','oct23',2068,680,1100,200),('k6','oct23',2070,1010,1210,170),('k-12','oct23',2112,3580,1115,170),('k-6 sun','oct23',2086,3305,1890,260),('k-8','oct23',2090,2918,1435,190),('k-4','oct23',1656,2752,1925,170),('k-2','oct23',1656,3175,2010,190),('rosette','oct23',2086,3715,1990,240)]
q=[]
for n,f,s,u,v,w in L:
    i=cv2.imread(f'{S}{f}/f_{s//2+1:04d}.jpg'); h=w; x=max(0,u-w//2); y=min(2160-h,max(0,v-h//2)); c=cv2.resize(i[y:y+h,x:x+w],(480,480),interpolation=cv2.INTER_CUBIC); q.append(cv2.putText(c,n,(6,24),0,.8,(0,255,255),2))
cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/sundial/raw/plq.jpg',np.vstack([np.hstack(q[i:i+4]) for i in range(0,12,4)]),[1,94])
