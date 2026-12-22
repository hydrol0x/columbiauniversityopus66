import cv2,sys,numpy as np
T=[]
for s in list(range(92,120,4))+list(range(1252,1348,6))+[2036,2064,2072,2080,2084,1780,1856,1864,1872]:
    i=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(s//2+1)); i=(((i/255.)**.7)*255).astype(np.uint8); i=cv2.resize(i[60:260],(480,150)); cv2.putText(i,str(s),(5,20),0,.6,(0,255,255),2); T.append(i)
while len(T)%4: T.append(T[-1]*0)
cv2.imwrite('e.jpg',np.vstack([np.hstack(T[k:k+4]) for k in range(0,len(T),4)]))
