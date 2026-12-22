import cv2,sys,numpy as np
out,cols=sys.argv[1],int(sys.argv[2]); ims=[]
for s in sys.argv[3:]:
    im=cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/all/f_{int(s)//2+1:04d}.jpg'); cv2.putText(im,s,(8,24),0,.8,(0,0,255),2); ims.append(im)
while len(ims)%cols: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)]),[1,92])
