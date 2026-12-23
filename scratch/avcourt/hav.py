# hav.py name:x,y ... : world (y,z) on Avery's east wall plane from q1 (2.2x) pixels of drone1:234
import numpy as np, cv2, sys
q=lambda x,y:(x/1.6,y/1.6+500)
W=[(59.17-.73,57.80),(59.17+.73,57.80),(59.17+.73,55.03),(59.17-.73,55.03),(59.17-.75,59.18),(59.17+.75,59.18),(59.17+.75,58.79),(59.17-.75,58.79)]
P=[q(437,565),q(590,580),q(590,1075),q(437,1092),q(430,283),q(585,318),q(585,397),q(430,365)]
H,_=cv2.findHomography(np.array(P,float),np.array(W,float))
for a in sys.argv[1:]:
    n,c=a.split(':'); x,y=map(float,c.split(',')); print(f'{n:14s}',np.round(cv2.perspectiveTransform(np.array([[(x/2.2,y/2.2)]],float),H)[0][0],2))
