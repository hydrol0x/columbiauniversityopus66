import json,sys
sys.path.insert(0,'tools')
from frame import ll2loc
E=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/raw/osm.json'))['elements']
print(len(E))
import collections
C=collections.Counter()
for e in E:
    t=e.get('tags') or {}
    n=t.get('name','')
    g=e.get('geometry') or ([dict(lon=e['lon'],lat=e['lat'])] if e['type']=='node' else [])
    if e['type']=='relation': g=[p for m in e.get('members',[]) for p in (m.get('geometry') or []) if p]
    g=[p for p in g if p]
    if not g: continue
    P=[ll2loc(p['lon'],p['lat']) for p in g]
    x=sum(p[0] for p in P)/len(P); y=sum(p[1] for p in P)/len(P)
    if 'orningside Park' in n: print(e['type'],e['id'],t,round(min(p[0] for p in P)),round(max(p[0] for p in P)),round(min(p[1] for p in P)),round(max(p[1] for p in P)))
    if 300<x<640 and -650<y<520:
        k=[a for a in ('highway','leisure','natural','barrier','amenity','historic','tourism','waterway','landuse','man_made','playground') if a in t]
        for a in k: C[a+'='+t[a]]+=1
for k,v in C.most_common(90): print(v,k)
