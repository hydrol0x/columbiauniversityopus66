# cmp.py: enlargements photo | ours
import cv2,numpy as np,sys
D='/tmp/claude-0/s/948675706019/scratchpad/noco4k/'
P={n:cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/userphotos/'+f) for n,f in (('plaza','noco_plaza_autumn.jpg'),('corner','noco_corner_from_above.jpg'))}
def c(o,n,x,y,w,h,f,pre='ph',q='overcast',vert=False):
    b=cv2.imread(D+f'{pre}_{n}_{q}.jpg'); r=lambda i:cv2.resize(i[y:y+h,x:x+w],None,fx=f,fy=f,interpolation=2); cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/nocoph/'+o,(np.vstack if vert else np.hstack)([r(P[n]),r(b)]),[1,93])
c('v.jpg','plaza',420,0,560,560,1.75); c('v2.jpg','corner',60,120,560,600,1.75); c('v3.jpg','corner',160,900,430,225,2.3); c('v4.jpg','plaza',540,580,640,165,3,vert=True)
