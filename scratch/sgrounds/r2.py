import sys; sys.path.insert(0,'.')
from refit import *
o=lambda x,y:(950+x*2,1250+(y-900)*2)
zf=lambda x,y:39.45
c=list(cam(1580)); c[0]=81.5; c[1]=-229.5
L=[(*o(760,1035),1,-225.2),(*o(940,1032),1,-225.2),(*o(500,915),1,-225.2),(*o(560,940),1,-225.2),(*o(760,1035),0,72.9),(*o(0,1090),1,-229.5),(*o(205,1090),1,-229.5),(*o(205,1090),0,74.15),(*o(235,1045),0,74.15)]
d=fitl(1580,lines=L,zf=zf,start=c,sig=(3,4,.3,3,.6,.3))
for n,q in dict(bnd=(205,1140),bnd2=(560,1130),bnd3=(940,1100),bndin=(205,1095)).items(): print(n,np.round(hit(d,*o(*q),zf),2))
from orth import orth; import cv2
r=orth(1580,72.5,-231,79,-224,39.45,180); cv2.imwrite('r/o1580.jpg',r)
