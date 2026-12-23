from gp import *
from scipy.optimize import least_squares
# shape: R,H,rim ; ro (plate tip out), ri (plate tip in), a (leg half angle), so (seat outer nose radius), si, hs, b (seat half angle)
def proj(q,X):
    f,s=F.view(q); F.size(3840,2160); c=F.cam(f,s); uv,_=v.project(np.atleast_2d(X),c); return uv
obs={
'tour:648':dict(rim=[(356,1468),(883,1437)],hole=(627,1438),out={(0,-1):(315,2045)if 0 else None}),
}
# seats numbered by k: axis angle = yaw+120k ; leg side s=-1/+1
O={
'tour:648':(35.8,175.6,46.28,-1.0*0+math.radians(170),[('L',356),('R',883),('hole',627,1438),('out',0,-1,997,1917),('out',0,1,1125,1760),('out',2,1,315,2045),('in',0,-1,657,1845),('in',2,1,612,1850),('so',0,-1,995,1690),('si',0,-1,836,1655),('so',0,1,1140,1572)]),
'tour:600':(None,None,None,None,[('L',2130),('R',2487),('hole',2297,1504),('out',0,-1,1940,1805),('out',0,1,2197,1912),('so',0,-1,1937,1630)]),
'tour:552':(None,None,None,None,[('L',2573),('R',2932),('out',0,-1,2672,1750),('out',0,1,3070,1743),('out',2,1,2392,1650),('out',2,-1,2503,1585),('out',1,-1,3110,1648),('in',0,-1,2740,1665),('in',0,1,2780,1665),('so',0,-1,2648,1553),('so',0,1,3052,1560),('so',2,1,2380,1495)]),
'tour:1392':(None,None,None,None,[('L',1901),('R',2190),('out',0,-1,1970,1678),('out',0,1,2297,1650),('out',2,1,1752,1617),('out',2,-1,1860,1555),('out',1,-1,2335,1575),('so',0,-1,1953,1510),('so',0,1,2298,1487),('so',2,1,1742,1478)]),
}
