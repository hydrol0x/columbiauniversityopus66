import cv2,sys,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F
F.size(3840,2160); H='/tmp/claude-0/s/948675706019/scratchpad/halls/'
for q in sys.argv[1:]:
    f=F.film('tour',q); o=cv2.imread(H+'o%s/ours.jpg'%q); r=[]
    for im in (f,o):
        a=cv2.resize(im,(1920,1080),interpolation=cv2.INTER_AREA)
        for x in range(100,1920,100): cv2.line(a,(x,0),(x,8),(0,255,255),2); cv2.putText(a,str(x*2),(x+3,12),0,.45,(0,255,255),1)
        for y in range(50,1080,50): cv2.line(a,(0,y),(8,y),(0,255,255),2); cv2.putText(a,str(y*2),(10,y+4),0,.42,(0,255,255),1)
        r.append(a)
    cv2.imwrite(H+'o%s/pair.jpg'%q,np.vstack(r))
