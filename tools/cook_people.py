#!/usr/bin/env python3
"""Where people go in and out: doors, shops and stairs to the subway from OpenStreetMap, one line each: x y weight kind.
usage: cook_people.py RAWDIR assets/world/doors.txt      (RAWDIR/osm.json as fetched by fetch_geodata.py)"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frame import ll2loc
EAT = ('cafe', 'restaurant', 'fast_food', 'bar', 'pub', 'ice_cream')
out = {}
for e in json.load(open(os.path.join(sys.argv[1], 'osm.json')))['elements']:
    t = e.get('tags', {})
    if e['type'] != 'node': continue
    x, y = ll2loc(e['lon'], e['lat']); campus = -112 < x < 122 and -255 < y < 200
    if not (-430 < x < 330 and -560 < y < 500): continue
    k = 'subway' if t.get('railway') == 'subway_entrance' else 'eat' if t.get('amenity') in EAT else 'shop' if t.get('shop', 'vacant') != 'vacant' or t.get('amenity') in ('bank', 'pharmacy', 'library') else 'door' if t.get('entrance') in ('main', 'yes') else None
    if k: out[e['id']] = (x, y, 7 if k == 'subway' else 1.3 if k == 'eat' else .9 if k == 'shop' else (3 if t['entrance'] == 'main' else 1.2) if campus else (.6 if t['entrance'] == 'main' else .3), k)
with open(sys.argv[2], 'w') as f:
    for x, y, w, k in sorted(out.values()): f.write('%.1f %.1f %.1f %s\n' % (x, y, w, k))
print(len(out), 'doors')
