import numpy as np,cv2; b=np.fromfile('/tmp/pic.raw',np.uint8).reshape(4096,4096,4)[:,:,2::-1]; G='/tmp/claude-0/s/948675706019/scratchpad/glass2/'
c=lambda x,y,w:cv2.resize(b[y:y+w//2,x:x+w][::-1],(960,480),interpolation=cv2.INTER_AREA); cv2.imwrite(G+'pic.jpg',np.vstack([np.hstack([c(0,1024,2048),c(0,2048,1024)]),np.hstack([c(1024,2560,1024),c(1024,2048,1024)])]))
