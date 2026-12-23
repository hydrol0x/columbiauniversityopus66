"""Broadway between W 113th and W 122nd Street: the paved ends of the median and the brick by the gate, for cook_world.py. The paint is laid by src/area_markings.cpp."""
from shapely.geometry import box, Polygon
from shapely.ops import unary_union

AREA = box(-164.5, -284.5, -117.5, 396.5)                       # surveyed more closely than the rest: trees stand clear of the kerb here
PAVED = [(-284, -275), (-264.9, -252), (-210.5, -194), (-187, -180.3), (-142.3, -112), (-96, -87), (-7.7, 7.6), (50.8, 57.5), (65, 71.3), (129.8, 137.3), (144.5, 151.3), (199.8, 207), (224, 231.2), (289.8, 297), (304.5, 311.2), (367.5, 375), (386, 394)]
BRICK = unary_union([box(-128, -120, -116.6, -62.2), box(-126, -2.9, -118.35, 4.9)])      # red herringbone by the gate and before Earl Hall
# the ends of the median at W 116th Street reach further than the city's outline (aerial of 2024, tour at 10, 14 and 16 s)
NOSES = unary_union([Polygon([(-143.95, -92), (-144.35, -94.6), (-144.1, -95.1), (-143.2, -95.6), (-141.0, -95.8), (-138.8, -95.55), (-137.75, -94.8), (-137.6, -94.3), (-137.75, -92)]),
                     Polygon([(-144.22, -114.2), (-144.22, -113.0), (-143.5, -112.1), (-142.1, -111.6), (-139.8, -111.6), (-138.4, -112.1), (-137.5, -113.0), (-137.45, -114.2)])])

def paved(): return unary_union([box(-146.5, a, -133, b) for a, b in PAVED])
