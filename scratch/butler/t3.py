import sys; sys.path.insert(0,'.')
from ortho import *
import cv2,numpy as np
r=[]
for s in (152,154):
    o=ortho(s,'y',-202.0,-13,13,39.8,44.0,65); r.append(o)
cv2.imwrite('t3.jpg',np.vstack(r)); print(r[0].shape)
