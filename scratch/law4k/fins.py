import cv2,numpy as np
from rect import *
from scipy.signal import find_peaks
for v,z0,z1 in (('drone1:248',66,71),('drone1:256',66,71),('drone1:260',66,71),('drone1:264',66,71)):
    o=rect(v,'x',161.9,-24,-81,z0,z1,40); g=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype(float); m=np.median(g,0); d=np.diff(cv2.GaussianBlur(m[None],(0,0),2)[0])
    p,_=find_peaks(-d if v!='drone1:264' else d,height=1.2,distance=30); y=-24-p/40; print(v,len(p),np.round(y,2)); print('   spacing',np.round(np.diff(y),2))
