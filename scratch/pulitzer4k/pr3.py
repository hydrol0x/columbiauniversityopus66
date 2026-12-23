from tri import *
import cv2,numpy as np
R='../pz4k_r/'
def pr(t,c,tags=('f1','f2'),w=1000):
    o=[film.film('tour',t)]+[cv2.imread(R+f'{g}/tour_{t}.jpg') for g in tags]
    return np.hstack([cv2.resize(x[c[1]:c[3],c[0]:c[2]],(w,int(w*(c[3]-c[1])/(c[2]-c[0]))),interpolation=cv2.INTER_AREA) for x in o])
