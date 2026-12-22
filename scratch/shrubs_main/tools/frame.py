"""Local campus frame: metres, +X toward Amsterdam Ave, +Y uptown, Z = NAVD88 height.
Origin is the centre of Low Library's rotunda; axes follow the Manhattan grid."""
import math
from pyproj import Transformer
FT = 0.3048
ANG = math.radians(-28.85)          # grid east measured from state-plane east
OX, OY = 994815.2, 233737.2         # EPSG:2263 feet
_c, _s = math.cos(ANG), math.sin(ANG)
_T = Transformer.from_crs(4326, 2263, always_xy=True)

def sp2loc(X, Y):
    dx, dy = X - OX, Y - OY
    return ((dx * _c + dy * _s) * FT, (-dx * _s + dy * _c) * FT)

def loc2sp(x, y):
    x, y = x / FT, y / FT
    return (OX + x * _c - y * _s, OY + x * _s + y * _c)

def ll2loc(lon, lat):
    return sp2loc(*_T.transform(lon, lat))
