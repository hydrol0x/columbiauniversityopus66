import cv2,sys,numpy as np
o,n,scale=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); ims=[]
for s in sys.argv[4:]:
    s=int(s); im=cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/all/f_{s//2+1:04d}.jpg'); im=cv2.resize(im,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC); cv2.putText(im,str(s),(5,20),0,.6,(0,255,255),2); ims.append(im)
while len(ims)%n: ims.append(ims[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]),[1,92])
