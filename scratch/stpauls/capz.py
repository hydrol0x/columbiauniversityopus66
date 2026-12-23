import cv2,numpy as np
C='/tmp/claude-0/s/948675706019/scratchpad/stpauls/work/'
R=[]
for s,b in (('900',(300,0,760,120)),('892',(380,60,840,300))):
    f=cv2.imread(C+f'f_{s}.png'); r=cv2.imread(C+f'r_{s}.png'); k=f.shape[1]/1133; x0,y0,x1,y1=b
    R+=[cv2.resize(im[int(y0*k):int(y1*k),int(x0*k):int(x1*k)],(1100,int(1100*(y1-y0)/(x1-x0))),interpolation=cv2.INTER_CUBIC) for im in (f,r)]
cv2.imwrite(C+'../w30.jpg',np.vstack(R))
