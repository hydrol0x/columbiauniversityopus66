from ortho import *
from calB import Bc; import calA; A=[v for v in vars(calA).values() if isinstance(v,calA.Cam)][0]
a='ref/4a09117u.png'; b='ref/4a11091u.png'
ortho(b,Bc,'y',75.27,72.8,79.2,18.6,21.2,170,'p1.jpg',step=.5)
ortho(b,Bc,'y',73.03,56.2,63,18.6,21.2,160,'p2.jpg',step=.5)
ortho(b,Bc,'y',73.98,57,62,-1.6,5.2,150,'p3.jpg',step=.5)
