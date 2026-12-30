"""Marks in a site's world.json what shows nowhere in the first picture, so that the door does not wait for it (docs/DOOR_HANDOVER.md). For trials: changes the site in place.
    python3 tools/door_marks.py SITE first_picture_pixels.csv [BOUND, pixels: 1] [TIER: 1]"""
import csv, json, os, sys
site, table = sys.argv[1:3]; bound = float(sys.argv[3]) if len(sys.argv) > 3 else 1; tier = sys.argv[4] if len(sys.argv) > 4 else '1'
VIEWS = [m + y for m in ('may', 'jan') for y in ('90', '0', '180', '270')]; seen = {r['file']: [r[v] for v in VIEWS] for r in csv.DictReader(open(table))}
path = site + '/world.json'; j = json.load(open(path)); near = j['sets']['near' + tier]; at = {f[0]: f for f in near['files']}
size = lambda n: sum(near['parts'][q[0]][1] for q in at[n][8]) if len(at[n]) > 8 else near['parts'][at[n][1]][1]
n = out = 0
for q in j['gate'][tier]:
    del q[3:]; v = seen.get(q[0].split('/')[-1])
    if v and all(v) and max(map(float, v)) < bound: q.append(sum(map(float, v))); n += 1; out += size(q[0])      # an empty field is not counted yet, and that is not nought
os.remove(path); json.dump(j, open(path, 'w')); print(n, 'files behind the door, %.1f MB' % (out / 1e6))      # removed first: sites may share the file by hard links
