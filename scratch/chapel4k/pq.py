import sys; sys.path.insert(0,'tools')
import campus_layout as L
from shapely.geometry import Point
for n in dir(L):
    v=getattr(L,n)
    if isinstance(v,list) and v and isinstance(v[0],tuple) and len(v[0])>=3 and hasattr(v[0][-1] if hasattr(v[0][-1],'contains') else v[0][2],'contains'):
        for p in ((85,-14.2),(85,-15.8),(85,-17),(97,-14.5),(97,-15.8),(93.5,-15.)):
            print(n,p,[q[:2] for q in v if any(hasattr(g,'contains') and g.contains(Point(p)) for g in q)])
