import sys; sys.path.insert(0,'.'); from ray import *
np.set_printoptions(precision=2,suppress=True)
print('parapet',hit('corner',461.7,180.6,0,-117.9),'hood top',hit('corner',455,204,0,-117.9), 'proj ZT,ZR',pj('corner',[-117.9,139.63,104.49]),pj('corner',[-117.9,139.63,105.39]))
for y in (0.,1.0,1.7,2.3): 
    yy=139.63+y; print('screen corner at y',yy,hit('corner',433.6,138.1,1,yy),hit('corner',433.6,180.6,1,yy),'far end top',hit('corner',512.8,196.6,1,yy),'bot',hit('corner',512.8,216.8,1,yy))
for x in (-116.9,-115.9,-114.9): print('x',x,hit('corner',433.6,138.1,0,x),hit('corner',155,143,0,x))
print('eave L',hit('corner',488.75,1089.4,1,139.63),'ridge L',hit('corner',511,1064,1,139.63))
for x in (-120,-117.9,-116): print('eave at x',x,hit('corner',488.75,1089.4,0,x),hit('corner',577,1089.4,0,x))
print('davit',hit('corner',150+1860/4.7,120+365/4.7,1,140.0),hit('corner',150+1700/4.7,120+350/4.7,1,140.0))
print('sqwin',hit('corner',160+625/2.4,920+447/2.4,0,-117.9),hit('corner',160+668/2.4,920+488/2.4,0,-117.9))
for nm,(u,q) in dict(topL=(171,1051),rowA=(171,1098),rowB=(171,1112),v1=(196,1080),v2=(222,1080),v3=(256,1080),v4=(291,1080),v5=(325,1080),end=(357,1080)).items(): print(nm,hit('corner',u,q,0,-117.4))
