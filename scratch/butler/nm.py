import sys; sys.path.insert(0,'.')
from ortho import *
import cv2,numpy as np
XC=-.37;P=3.655
for sec,ks in ((1744,(3,4,5,6)),(1748,(1,2,3,4,5))):
    r=[]
    for k in ks:
        x=XC+k*P
        o=ortho(sec,'y',-211.6,x-1.6,x+1.6,49.4,51.6,220,S=4); o=o[:,::-1]; o=sharp(o); cv2.putText(o,f'{sec} k{k}',(5,20),0,.6,(0,255,255),1); r.append(cv2.resize(o,(704,484)))
    cv2.imwrite(f'nm_{sec}.jpg',np.vstack([np.hstack(r[i:i+2]) for i in range(0,len(r)//2*2,2)]))
