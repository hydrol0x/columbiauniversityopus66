# reference sheet of lawns: film crops at three distances
import cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'
im=lambda t:cv2.imread(S+'refvid/tour/f_%04d.jpg'%(t//2+1))
a=[im(172)[1300:2160,1900:3428],im(204)[1200:2060,0:1528],im(292)[1200:2060,1000:2528],im(420)[1300:2160,1000:2528]]
a=[cv2.resize(x,(1018,573),interpolation=3) for x in a]; cv2.imwrite(S+'edge/gr.jpg',np.vstack([np.hstack(a[:2]),np.hstack(a[2:])]),[1,88])
