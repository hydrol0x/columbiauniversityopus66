from tri import *
import cv2,numpy as np
def crop(v,ca,cb,tags,W=950,H=560):
    f,s=v.split(':'); a=film.film(f,s); a=cv2.resize(a,(3840,2160)); o=[(a,ca)]+[(cv2.imread(f'../pz4k_r/{t}/{f}_{s}.jpg'),cb) for t in tags]
    return np.hstack([cv2.resize(x[c[1]:c[3],c[0]:c[2]],(W,H),interpolation=cv2.INTER_CUBIC) for x,c in o])
