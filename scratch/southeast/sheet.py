import cv2,sys,numpy as np
o=sys.argv[1]; c=int(sys.argv[2]); ims=[]
for s in map(int,sys.argv[3:]):
    im=cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/all/f_{s//2+1:04d}.jpg'); cv2.putText(im,str(s),(5,30),0,1,(0,255,255),2); ims.append(im)
while len(ims)%c: ims.append(ims[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(ims[i:i+c]) for i in range(0,len(ims),c)]))
