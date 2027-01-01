"""What shows nowhere in the first picture, so that the door does not wait for it (docs/DOOR_HANDOVER.md, docs/WEBSPEED.md). It comes first of all that comes afterwards.
    python3 tools/door_marks.py --table COUNT.csv build-web/cookedK [BOUND] > assets/world/unseenK.txt      from a count of the very world that lies there (docs/world/first_picture_count.patch): what tools/web_bundle.py reads
    python3 tools/door_marks.py SITE COUNT.csv [BOUND, pixels: 1] [TIER: 1]                                  for trials: marks a finished site in place, whatever world the count is of
A line of the table: NAME SUM PIXELS. The sum is that of the cooked file: packs are numbered anew by every cook, and a mark for another file of the same name would let the door open upon a hole. So a file that has changed has no mark, and is waited for as ever."""
import csv, hashlib, json, os, sys
def seen(table):      # an empty field is not counted yet, and that is not nought
    rows = list(csv.DictReader(open(table))); views = [c for c in rows[0] if c not in ('file', 'MB')]; return {r['file']: [float(r[v]) for v in views] for r in rows if all(r[v] for v in views)}
def summed(path): return hashlib.sha1(open(path, 'rb').read()).hexdigest()[:12]
def marks(table, cooked):      # -> {name: pixels} of those files that are still the ones that were counted
    if not os.path.exists(table): return {}
    rows = [l.split() for l in open(table) if l.strip() and l[0] != '#']; return {n: float(px) for n, s, px in rows if os.path.exists(f'{cooked}/{n}') and summed(f'{cooked}/{n}') == s}
if __name__ == '__main__':
    if sys.argv[1] == '--table':
        table, cooked = sys.argv[2:4]; bound = float(sys.argv[4]) if len(sys.argv) > 4 else 1
        for n, v in sorted(seen(table).items()):
            if max(v) < bound and os.path.exists(f'{cooked}/{n}'): print(n, summed(f'{cooked}/{n}'), f'{sum(v):g}')
        sys.exit()
    site, table = sys.argv[1:3]; bound = float(sys.argv[3]) if len(sys.argv) > 3 else 1; tier = sys.argv[4] if len(sys.argv) > 4 else '1'; px = seen(table)
    path = site + '/world.json'; j = json.load(open(path)); near = j['sets']['near' + tier]; at = {f[0]: f for f in near['files']}
    size = lambda n: sum(near['parts'][q[0]][1] for q in at[n][8]) if len(at[n]) > 8 else near['parts'][at[n][1]][1]
    n = out = 0
    for q in j['gate'][tier]:
        del q[3:]; v = px.get(q[0].split('/')[-1])
        if v and max(v) < bound: q.append(sum(v)); n += 1; out += size(q[0])
    os.remove(path); json.dump(j, open(path, 'w')); print(n, 'files behind the door, %.1f MB' % (out / 1e6))      # removed first: sites may share the file by hard links
