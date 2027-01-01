#!/usr/bin/env python3
# What does somebody fetch who has all of the version online in the browser's store, once the new one is out?   tools/anew.py world-ONLINE.json build-web/site/world.json [TIER]
# A block counts as there if all its parts have the names of the version online, or if the new list tells where the same block lay before (`was`, WAS= in tools/web_bundle.py). One changed part of a block is enough, and all of it is fetched in its new packing.
import json, sys
o, n = (json.load(open(f)) for f in sys.argv[1:3]); tier = sys.argv[3] if len(sys.argv) > 3 else '1'; name = lambda p: p[3] if len(p) > 3 else p[0]; have = {name(p) for v in o['sets'].values() for p in v['parts']}; parts = lambda f: [k[0] for k in f[8]] if len(f) > 8 and f[8] else [f[1]]
for title, sets in (('before the door (without the pieces near by and the engine)', n['tiers'][tier]), ('behind it, for everybody', ['more' + tier, 'sound']), ('pieces near by, as one walks: all of them', ['near' + tier])):
    size = anew = 0; big = []
    for s in sets:
        v = n['sets'][s]; was = {f[0] for f in v.get('was', {}).get('files', [])}; need = set(); size += sum(p[1] for p in v['parts'])
        for f in v['files']:
            miss = {k for k in parts(f) if name(v['parts'][k]) not in have} if f[0] not in was else set(); need |= miss
            if miss: big.append((sum(v['parts'][k][1] for k in miss), f[0]))
        anew += sum(v['parts'][k][1] for k in need)
    print(f'{title}: {anew / 1e6:.1f} of {size / 1e6:.1f} MB', '| most of it:', ', '.join(f'{f.split("/")[-1]} {b / 1e6:.1f}' for b, f in sorted(set(big), reverse=True)[:6]))
