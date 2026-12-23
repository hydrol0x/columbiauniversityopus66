import sys; sys.path.insert(0,'.'); sys.path.insert(0,'/home/user/columbiauniversityopus66/tools')
from tp import *
from frame import ll2loc
import json
np.set_printoptions(suppress=True)
G=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/raw/buildings_near.geojson'))['features']
best=[]
for f in G:
    g=f['geometry']; 
    for p in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]):
        for c in p[0]:
            x,y=ll2loc(*c[:2])
            if -62<x<-46 and 68<y<84: best.append((round(x,2),round(y,2),f['properties']['bin']))
print(sorted(set(best)))
