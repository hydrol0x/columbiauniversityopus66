"""Packs the runtime assets for the browser: 1K textures, packed world data, one download for the overcast light and one for every other hour."""
import hashlib, io, json, os, subprocess, sys
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = os.path.join(R, 'build-web', 'site'); T = os.path.join(R, 'build-web', 'tmp'); os.makedirs(T, exist_ok=True); os.makedirs(O, exist_ok=True)
SIZE, PART = 1024, 24 << 20
HEAD = b'MORNINGSIDE PACK'  # A part must not begin with a picture's first bytes: hosts sniff them and refuse the file.
core = []
for n, st in (('terrain', 4), ('buildings', 12), ('ground', 36), ('riverpark', 12), ('riverside_z', 4)):
    dst = f'{T}/{n}.pak'; src = f'{R}/assets/world/{n}.bin'
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src): subprocess.run([f'{R}/build/morningside', '--pack', src, dst, str(st)], check=True)
    core.append((f'assets/world/{n}.pak', open(dst, 'rb').read()))
for n in ('features', 'riverside'): core.append((f'assets/world/{n}.json', open(f'{R}/assets/world/{n}.json', 'rb').read()))
for n in ('caps.txt', 'moves.txt', 'close_ground.bin', 'close_z.bin', 'paving.bin', 'north_ground.bin', 'south_ground.bin', 'south_far.bin', 'skyline.pak', 'skyland.pak', 'skyroad.pak', 'chapel_light.pak'): core.append((f'assets/world/{n}', open(f'{R}/assets/world/{n}', 'rb').read()))
core.append(('assets/world/rooftone.bin', open(f'{R}/assets/world/rooftone.bin', 'rb').read()))      # how pale each flat roof is
core.append(('assets/world/floors.txt', open(f'{R}/assets/world/floors.txt', 'rb').read()))      # the ground on the plots that no house covers
core.append(('assets/world/walls.txt', open(f'{R}/assets/world/walls.txt', 'rb').read()))      # back walls that a few houses left out (city.cpp)
core.append(('assets/world/drive_level.bin', open(f'{R}/assets/world/drive_level.bin', 'rb').read()))      # true heights of Morningside Drive (area_drivelevel.cpp)
for d in ('shaders', 'assets/ui', 'assets/models', 'assets/type', 'assets/person', 'assets/birds', 'assets/dogs'):
    for f in sorted(os.path.relpath(os.path.join(a, q), f'{R}/{d}') for a, _, b in os.walk(f'{R}/{d}') for q in b):
        if not f.endswith('.txt'): core.append((f'{d}/{f}', open(f'{R}/{d}/{f}', 'rb').read()))
for f in sorted(os.listdir(f'{R}/assets/sound')):
    if not f.endswith('.md'): core.append((f'assets/sound/{f}', open(f'{R}/assets/sound/{f}', 'rb').read()))
for f in sorted(os.listdir(f'{R}/assets/textures')):
    p = f'{R}/assets/textures/{f}'
    if os.path.isdir(p): continue
    if f.endswith('.jpg'):
        im = Image.open(p)
        if im.size[0] > SIZE: im = im.resize((SIZE, SIZE), Image.BOX)
        b = io.BytesIO(); im.save(b, 'JPEG', quality=80 if '_n.' in f else 78, subsampling=2); core.append((f'assets/textures/{f}', b.getvalue()))
    else: core.append((f'assets/textures/{f}', open(p, 'rb').read()))
for f in sorted(os.listdir(f'{R}/assets/textures/rooms')):      # pictures of rooms: half the size, and the distances untouched by any smoothing across their edges
    p = f'{R}/assets/textures/rooms/{f}'
    if f.endswith('.txt'): core.append((f'assets/textures/rooms/{f}', open(p, 'rb').read())); continue
    im = Image.open(p); im = im.resize((im.size[0] // 2, im.size[1] // 2), Image.BOX if f.endswith('.jpg') else Image.NEAREST) if im.size[1] > 256 else im; b = io.BytesIO(); im.save(b, 'JPEG' if f.endswith('.jpg') else 'PNG', quality=80); core.append((f'assets/textures/rooms/{f}', b.getvalue()))
index = {'core': {'files': [], 'parts': []}, 'lights': [], 'inside': {}}
os.makedirs(f'{O}/inside', exist_ok=True)
for f in sorted(os.listdir(f'{R}/assets/inside')):      # interiors: their plans go with the world, their packs are fetched when somebody comes near (Module.needInside)
    d = open(f'{R}/assets/inside/{f}', 'rb').read(); n, e = os.path.splitext(f)
    if e == '.plan': core.append((f'assets/inside/{f}', d))
    elif e == '.pak': q = f'inside/{n}-{hashlib.sha1(d).hexdigest()[:6]}.pak'; open(f'{O}/{q}', 'wb').write(d); index['inside'][n] = q
for f in os.listdir(f'{O}/inside'):
    if f'inside/{f}' not in index['inside'].values(): os.remove(f'{O}/inside/{f}')
def write(name, items):
    parts, files, cur = [], [], bytearray(HEAD)
    def flush():
        if len(cur) > len(HEAD): fn = f'{name}{len(parts)}-{hashlib.sha1(cur).hexdigest()[:6]}.bin'; open(f'{O}/{fn}', 'wb').write(cur); parts.append([fn, len(cur)]); cur[:] = HEAD
    for path, data in items:
        if len(cur) + len(data) > PART: flush()
        files.append([path, len(parts), len(cur), len(data)]); cur.extend(data)
    flush(); return {'files': files, 'parts': parts}
for k in (0, 1): core.append((f'assets/light/gi{k}_open.pak', open(f'{R}/assets/light/gi{k}_open.pak', 'rb').read()))      # shared by every light
core.append(('assets/light/open.pak', open(f'{R}/assets/light/open.pak', 'rb').read()))      # how open the sky is over the ground
index['core'] = write('core', core)
for p, names in (('overcast', ('sky_overcast', 'gi0_overcast', 'gi1_overcast')), ('day', ('gi1_sky', 'gi1_lamps', 'sun1', 'gi0_sky', 'gi0_lamps', 'sun0'))):      # the overcast looks; every other hour and weather
    index['lights'].append(write('light-' + p, [(f'assets/light/{n}.pak', open(f'{R}/assets/light/{n}.pak', 'rb').read()) for n in names]))
json.dump(index, open(f'{O}/index.json', 'w')); keep = {p[0] for q in [index['core']] + index['lights'] for p in q['parts']}      # named by content: a new version can be uploaded beside the running one, its index last
for f in os.listdir(O):
    if f.endswith('.bin') and f not in keep: os.remove(f'{O}/{f}')
print('core %.1f MB, overcast light %.1f MB, any hour %.1f MB' % tuple(sum(p[1] for p in q['parts']) / 1e6 for q in [index['core']] + index['lights']))
