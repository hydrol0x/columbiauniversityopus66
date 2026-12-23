import json,sys
sys.path.insert(0,'tools')
from frame import ll2loc
from shapely.geometry import Polygon,Point,LineString
E=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/raw/osm.json'))['elements']
g=[e for e in E if e['id']==39243853][0]['geometry']
park=Polygon([ll2loc(p['lon'],p['lat']) for p in g]).simplify(.3)
print([ (round(x),round(y)) for x,y in park.exterior.coords])
pb=park.buffer(12); out=[]
for e in E:
    t=e.get('tags') or {}
    if not t or e['id']==39243853: continue
    q=e.get('geometry') or ([dict(lon=e['lon'],lat=e['lat'])] if e['type']=='node' else [])
    q=[p for p in q if p]
    if not q: continue
    P=[ll2loc(p['lon'],p['lat']) for p in q]
    G=Point(P[0]) if len(P)==1 else LineString(P)
    if not G.intersects(pb): continue
    out.append(dict(id=e['id'],t=t,p=[(round(x,2),round(y,2)) for x,y in P]))
json.dump(dict(park=list(park.exterior.coords),f=out),open(sys.argv[1],'w'))
for o in out:
    t=o['t']
    if t.get('highway') in('crossing','traffic_signals','bus_stop') or t.get('natural')=='tree' or t.get('barrier')=='kerb' or t.get('amenity')=='bench': continue
    if 'building' in t: continue
    s=' '.join(f'{k}={v}' for k,v in t.items() if k not in('source',) and not k.startswith('addr') and not k.startswith('wik'))
    L=LineString(o['p']).length if len(o['p'])>1 else 0
    print(o['p'][0],o['p'][-1] if L else '',round(L),len(o['p']),s[:170])
