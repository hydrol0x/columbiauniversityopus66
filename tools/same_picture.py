#!/usr/bin/env python3
"""Does a switch (src/lists.cpp) leave the picture as it is, to the bit?

  python3 tools/same_picture.py "wedge 0" "farshade 1" "strips 1,slim 1"

Each argument is one way to compare with the program as it stands. Every view is drawn still and at the
end of a walk of 24 frames, and once more without any change ("again"): what that line shows is the program's own
spread. OLD=path/to/other/program draws the views with a second program too ("other").
VIEWS=file: lines "name preset x y z yaw pitch fov" (default tests/same_views.txt). KEEP=dir keeps the pictures of
pairs that differ. SIZE=1512x900.
"""
import os, subprocess, sys, tempfile
import numpy as np
from PIL import Image
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
views = [l.split() for l in open(os.environ.get('VIEWS', root + '/tests/same_views.txt')) if l.strip() and l[0] != '#']
size = os.environ.get('SIZE', '1512x900').split('x'); ways = [('again', '')] + [(w.replace(' ', '').replace(',', '+'), w) for w in sys.argv[1:]]
now = {}
for l in open(root + '/src/lists.cpp'):
    if l.startswith('Switch gSwitch'):
        for part in l.split('{"')[1:]: now[part.split('"')[0]] = part.rstrip('}; \n').rstrip(',').rstrip('} ').split(',')[-1].strip()
def lines(tag, sets):
    out = ['set %s %s' % (k, v) for k, v in now.items()] + ['set ' + s.strip() for s in sets.split(',') if s.strip()]
    for kind, move in (('still', 'move'), ('walk', 'move 24,.063,0,.4')):
        out += [move] + ['%s_%s_%s %s' % (tag, kind, v[0], ' '.join(v[1:])) for v in views]
    return out
def draw(program, text, to):
    with open(to + '.list', 'w') as f: f.write('\n'.join(text) + '\n')
    r = subprocess.run([program, '--shots', to + '.list', to, '--size', *size, '--frames', '8'], cwd=root, env={**os.environ, 'LOSSLESS': '1'}, stderr=subprocess.PIPE, text=True)
    if r.returncode or 'no switch' in r.stderr: sys.exit(r.stderr[-2000:])
bad = 0
with tempfile.TemporaryDirectory(prefix='same_') as d:
    draw(root + '/build/morningside', sum((lines(str(k), w) for k, (_, w) in enumerate([('as it is', '')] + ways)), []), d + '/a')
    if os.environ.get('OLD'): draw(os.path.abspath(os.environ['OLD']), [l for l in lines('other', '') if not l.startswith('set')], d + '/b')
    get = lambda q, t, kind, v: np.asarray(Image.open('%s/%s/%s_%s_%s.png' % (d, q, t, kind, v)).convert('RGB')).astype(np.int16)
    print('mean difference of 255 / largest / pixels off by more than 16')
    for v in [v[0] for v in views]:
        for kind in ('still', 'walk'):
            a = get('a', '0', kind, v); o = '%-12s%-6s' % (v, kind)
            for k, (n, _) in enumerate(ways + ([('other', '')] if os.environ.get('OLD') else [])):
                q, t = ('b', 'other') if n == 'other' else ('a', str(k + 1)); e = np.abs(get(q, t, kind, v) - a); m = e.mean(); many = int((e.max(2) > 16).sum()); bad += n != 'again' and m > .3
                o += '  %s %s' % (n, 'equal' if not e.any() else '%.4f/%d/%d' % (m, e.max(), many))
                if e.any() and os.environ.get('KEEP'): os.makedirs(os.environ['KEEP'], exist_ok=True); Image.fromarray(np.concatenate([a, get(q, t, kind, v), np.minimum(e * 8, 255)], 1).astype(np.uint8)).save('%s/%s_%s_%s.jpg' % (os.environ['KEEP'], v, kind, n), quality=90)
            print(o, flush=True)
print('same picture' if not bad else '%d pictures differ by more than .3 of 255' % bad); sys.exit(bad != 0)
