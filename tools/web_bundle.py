"""Packs what the browser reads into build-web/site: the cooked world of every tier (morningside --cook), pictures at the size a tier shows, light, people, sounds. world.json names it all.

A set is a list of files in parts of at most 8 MB, named by their content: hosts limit the size of a file, a part that has not changed is not downloaded twice, and a new version can be uploaded beside the running one, world.json last.
A file of the world that is larger than that is a part of its own, cut into several files: [name, bytes, [[file, bytes], ...]]. tools/publish.sh makes of build-web/site what goes to the hosts."""
import concurrent.futures, hashlib, io, json, os, struct, zlib
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = os.path.join(R, 'build-web'); O = os.path.join(W, 'site'); T = os.path.join(W, 'tmp'); os.makedirs(T, exist_ok=True); os.makedirs(O, exist_ok=True)
PART = 8 << 20; HEAD = b'MORNINGSIDE PACK'  # A part must not begin with a picture's first bytes: hosts sniff them and refuse the file.
PLAIN, DEFLATED, PICTURE, _, WITHALPHA = range(5)  # what loader-worker.js does with a file
ONCE, AGAIN, OPEN = range(3)  # the engine reads it once; it may ask again; the same, and it stays unpacked
def cached(key, make):  # results of slow work, kept under a hash of what went in
    p = os.path.join(T, hashlib.sha1(repr(key).encode()).hexdigest())
    if not os.path.exists(p):
        d = make()
        with open(p + '.part', 'wb') as f: f.write(d)
        os.replace(p + '.part', p)
    return open(p, 'rb').read()
def stamp(p): s = os.stat(p); return (os.path.relpath(p, R), s.st_size, int(s.st_mtime))
def deflate(p, what=AGAIN):
    raw = open(p, 'rb').read(); d = cached(('deflate', hashlib.sha1(raw).hexdigest()), lambda: zlib.compress(raw, 9)); return [(DEFLATED, d, None, what) if len(d) < len(raw) * .97 else (PLAIN, raw, None, what)][0]
def webp(im, q): b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6); return b.getvalue()
def picture(p, most, q):  # at most so many pixels wide; clear parts travel in a second picture
    def small():
        im = Image.open(p); w, h = im.size; k = max(1, w // most); im = im.convert('RGBA' if im.mode == 'RGBA' else 'RGB')
        if k == 1: return im
        if im.mode == 'RGB': return im.resize((w // k, h // k), Image.BOX)
        o = im.convert('RGB').resize((w // k, h // k), Image.BOX); o.putalpha(im.getchannel('A').resize((w // k, h // k), Image.BOX)); return o  # colour and cover apart: together Pillow makes clear parts black, and that ran into the rim of every leaf
    a = cached(('colour2', stamp(p), most, q), lambda: webp(small().convert('RGB'), q)); im = Image.open(p)
    if im.mode != 'RGBA' or im.getextrema()[3][0] == 255: return PICTURE, a, None, ONCE
    return WITHALPHA, a, cached(('alpha', stamp(p), most, q), lambda: webp(small().getchannel('A').convert('RGB'), 88)), ONCE
def exact(p, most):  # numbers in a picture (distances): nothing may be smoothed or lost
    def make():
        im = Image.open(p).convert('RGB'); k = max(1, im.size[0] // most); im = im.resize((im.size[0] // k, im.size[1] // k), Image.NEAREST); b = io.BytesIO(); im.save(b, 'WEBP', lossless=True, quality=100, method=6); return b.getvalue()
    return PICTURE, cached(('exact', stamp(p), most), make), None, ONCE
def under(d, skip=()): return [os.path.relpath(os.path.join(a, f), R) for a, _, b in sorted(os.walk(os.path.join(R, d), followlinks=True)) for f in sorted(b) if not f.endswith(skip)]
def base(low):
    yield from inside('.plan')
    for f in under('shaders') + ['assets/ui/font.json', 'assets/world/sprigs.bin', 'assets/textures/rooms/rooms.txt']: yield f, lambda f=f: deflate(f'{R}/{f}', OPEN if f.startswith('shaders') or f.startswith('assets/ui') else ONCE)
    for f in ('assets/light/open.pak', 'assets/world/nav.bin', 'assets/world/doors.txt'): yield f, lambda f=f: quarter(f'{R}/{f}') if low and f.endswith('open.pak') else deflate(f'{R}/{f}', OPEN)
    yield 'assets/ui/font.png', lambda: exact(f'{R}/assets/ui/font.png', 4096)
def pictures(size):
    d = 'assets/textures'
    for f in sorted(os.listdir(f'{R}/{d}')):
        if f.endswith('.jpg'): yield f'{d}/{f}', lambda f=f: picture(f'{R}/{d}/{f}', size, 72 if f.endswith('_n.jpg') else 74 if f.endswith('_c.jpg') else 60)
        elif f.endswith('.png'): yield f'{d}/{f}', lambda f=f: picture(f'{R}/{d}/{f}', min(size, 1024), 74)
    for f in sorted(os.listdir(f'{R}/{d}/rooms')):
        half = min(512, size); p = f'{R}/{d}/rooms/{f}'
        if f.endswith('.txt'): continue
        yield f'{d}/rooms/{f}', lambda f=f, p=p: (exact(p, half if Image.open(p).size[0] > 512 else half // 2) if f.endswith('.png') else picture(p, half if Image.open(p).size[0] > 512 else half // 2, 72))
    HEADS = {'face.bin': 0, 'skin_n.jpg': min(4096, size * 2), 'fine_0eye_n.jpg': 1024, 'fine_1hair_n.jpg': 1024}      # what players' own heads share (src/ownhead.cpp)
    for n, most in HEADS.items(): f = f'assets/ownhead/shared/{n}'; yield f, lambda f=f, most=most: picture(f'{R}/{f}', most, 82) if most else deflate(f'{R}/{f}', ONCE)
    for f in under('assets/person'):
        if '/person/face/' in f: continue      # side A's people of their own, not in this version
        if f.endswith(('.jpg', '.png')): yield f, lambda f=f: picture(f'{R}/{f}', min(1024, size), 74)
def halved(p):  # the light of the campus with probes every four metres instead of two (render.cpp: saveVolume): for telephones, a quarter of the size
    def make():
        d = open(p, 'rb').read(); n, st = struct.unpack('<II', d[:8]); raw = np.cumsum(np.frombuffer(zlib.decompress(d[8:]), np.uint8).reshape(st, n // st), axis=1, dtype=np.uint8).T.reshape(-1); nx, ny, nz = struct.unpack('<iii', raw[:12].tobytes()); head = bytearray(raw[:48].tobytes()); cell = struct.unpack_from('<3f', head, 24)
        v = raw[48:].reshape(nz, ny, nx, st).astype(np.uint16); v = np.pad(v, ((0, 0), (0, ny & 1), (0, nx & 1), (0, 0)), 'edge'); v = (v[:, ::2, ::2] + v[:, 1::2, ::2] + v[:, ::2, 1::2] + v[:, 1::2, 1::2] + 2) // 4; struct.pack_into('<iii', head, 0, v.shape[2], v.shape[1], nz); struct.pack_into('<3f', head, 24, cell[0] * 2, cell[1] * 2, cell[2])
        o = np.concatenate([np.frombuffer(bytes(head), np.uint8), v.astype(np.uint8).reshape(-1)]).reshape(-1, st).T; return struct.pack('<II', o.size, st) + zlib.compress(np.diff(o, axis=1, prepend=np.uint8(0)).astype(np.uint8).tobytes(), 9)
    return PLAIN, cached(('halved', stamp(p)), make), None, OPEN
def light(names, half=False):
    for n in names: yield f'assets/light/{n}.pak', lambda n=n: halved(f'{R}/assets/light/{n}.pak') if half and n.startswith('gi0') else deflate(f'{R}/assets/light/{n}.pak', OPEN)
def quarter(p):  # how open the sky is over the ground, 32 cm instead of 16
    def make():
        d = open(p, 'rb').read(); n, st = struct.unpack('<II', d[:8]); raw = np.cumsum(np.frombuffer(zlib.decompress(d[8:]), np.uint8).reshape(st, n // st), axis=1, dtype=np.uint8).T.reshape(-1); w, h = struct.unpack('<ii', raw[:8].tobytes()); v = raw[24:24 + w * h].reshape(h, w).astype(np.uint16); v = np.pad(v, ((0, h & 1), (0, w & 1)), 'edge'); v = ((v[::2, ::2] + v[1::2, ::2] + v[::2, 1::2] + v[1::2, 1::2] + 2) // 4).astype(np.uint8)
        o = np.concatenate([np.frombuffer(struct.pack('<ii', v.shape[1], v.shape[0]) + raw[8:24].tobytes(), np.uint8), v.reshape(-1)]); return struct.pack('<II', o.size, 1) + zlib.compress(np.diff(o, prepend=np.uint8(0)).astype(np.uint8).tobytes(), 9)
    return PLAIN, cached(('quarter', stamp(p)), make), None, OPEN
def cooked(tier):  # names of the blocks: those one waits for, those that follow, pieces that come when somebody gets near
    d = os.path.join(W, f'cooked{tier}'); late = open(f'{d}/late.txt').read().split(); order = {'world.blk': 0, 'walk.blk': 1, 'life.blk': 2, 'maps.blk': 3, 'people.blk': 4}; all = sorted((f for f in os.listdir(d) if f.endswith('.blk')), key=lambda f: (order.get(f, 9), f)); near = [f for f in all if f.startswith(('square', 'pack'))]
    return [f for f in all if f[:-4] not in late and f not in near], [f'{n}.blk' for n in late], near
def blocks(tier, names):
    for f in names: yield f'cooked/{f}', lambda f=f: deflate(f'{W}/cooked{tier}/{f}', ONCE)
def later(size):  # letters, birds and dogs
    for f in ('assets/birds/birds.bin', 'assets/dogs/dogs.bin'): yield f, lambda f=f: deflate(f'{R}/{f}', ONCE)
    for f in sorted(os.listdir(f'{R}/assets/birds')):
        if f.endswith(('.jpg', '.png')): yield f'assets/birds/{f}', lambda f=f: (*picture(f'{R}/assets/birds/{f}', 4096 if f == 'wings.png' else 512, 74)[:3], OPEN if f.endswith('_h.jpg') else ONCE)      # _h: the plumages of one bird share a mask (render.cpp: loadLayers) and read it one after the other; those that came too late glittered all over
    for f in ('print.bin', 'art.txt'): yield f'assets/type/{f}', lambda f=f: deflate(f'{R}/assets/type/{f}', ONCE)
    for f in ['print.png'] + sorted(f for f in os.listdir(f'{R}/assets/type') if f.startswith('art') and f.endswith('.png')): yield f'assets/type/{f}', lambda f=f: exact(f'{R}/assets/type/{f}', 4096)
def sounds():
    for d in ('assets/sound', 'assets/sound_varied'):
        for f in sorted(os.listdir(f'{R}/{d}')) if os.path.isdir(f'{R}/{d}') else []:
            if not f.endswith('.md'): yield f'{d}/{f}', lambda f=f, d=d: deflate(f'{R}/{d}/{f}', OPEN)
def inside(what):  # houses one can enter (docs/INTERIORS.md): the plans come with the world, a pack when somebody is near its house
    d = 'assets/inside'
    for f in sorted(os.listdir(f'{R}/{d}')) if os.path.isdir(f'{R}/{d}') else []:
        if f.endswith(what): yield f'{d}/{f}', lambda f=f: deflate(f'{R}/{d}/{f}', OPEN) if what == '.plan' else (PLAIN, open(f'{R}/{d}/{f}', 'rb').read(), None, ONCE)
def write(items, alone=False):  # alone: a part for each file
    items = list(items); names, makes = zip(*items) if items else ((), ()); parts, files, cur = [], [], bytearray(HEAD)
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get('JOBS', os.cpu_count() or 4))) as pool: made = list(pool.map(lambda f: f(), makes))
    def flush():
        if len(cur) == len(HEAD): return
        def put(d): n = f'w-{hashlib.sha1(d).hexdigest()[:12]}.bin'; open(f'{O}/{n}', 'wb').write(d); return n
        if len(cur) <= PART * 5 // 4: parts.append([put(cur), len(cur)])
        else: size = -(-len(cur) // -(-len(cur) // PART)); cut = [cur[at:at + size] for at in range(0, len(cur), size)]; parts.append(['w-' + hashlib.sha1(cur).hexdigest()[:12], len(cur), [[put(c), len(c)] for c in cut]])
        cur[:] = HEAD
    for path, (kind, a, b, keep) in zip(names, made):
        if alone or len(cur) + len(a) + len(b or b'') > PART: flush()
        e = [path, len(parts), len(cur), len(a), kind, 0, keep]; cur.extend(a)
        if b: e.append([len(cur), len(b)]); cur.extend(b)
        files.append(e)
    flush(); return {'files': files, 'parts': parts}
OVERCAST, ANYHOUR = ['sky_overcast', 'gi0_open', 'gi1_open', 'gi0_overcast', 'gi1_overcast'], ['gi1_sky', 'gi1_lamps', 'sun1', 'gi0_sky', 'gi0_lamps', 'sun0']
sets = {'sound': write(sounds()), 'inside': write(inside('.pak'), True)}; tiers = [k for k in range(3) if os.path.exists(os.path.join(W, f'cooked{k}', 'late.txt'))]; index = {'v': 1, 'tiers': {}, 'later': {}}
for k in tiers:
    size = 512 if k == 0 else 1024; name = f'pictures{size}'; low = 'half' if k == 0 else 'full'
    if name not in sets: sets[f'base-{low}'] = write(base(k == 0)); sets[name] = write(pictures(size)); sets[f'overcast-{low}'] = write(light(OVERCAST, k == 0)); sets[f'anyhour-{low}'] = write(light(ANYHOUR, k == 0))
    now, late, near = cooked(k); sets[f'tier{k}'] = write(blocks(k, now)); sets[f'more{k}'] = write(list(blocks(k, late)) + list(later(size))); sets[f'near{k}'] = write(blocks(k, near), True); index['tiers'][k] = [f'tier{k}', f'base-{low}', name, f'overcast-{low}']; index['later'][k] = [f'anyhour-{low}']
index['sets'] = sets
def lay(d, ext): n = f'engine-{hashlib.sha1(d).hexdigest()[:12]}.{ext}'; open(f'{O}/{n}', 'wb').write(d); return n
wasm = zlib.compress(open(f'{W}/engine.wasm', 'rb').read(), 9); engine = {'js': lay(open(f'{W}/engine.js', 'rb').read(), 'js'), 'wasm': lay(wasm, 'bin'), 'size': len(wasm), 'packed': 1}; packed = len(wasm)  # packed here, for not every host does it
index['engine'] = engine; json.dump(index, open(f'{O}/world.json', 'w'), separators=(',', ':'))
keep = {f for s in sets.values() for p in s['parts'] for f in ([q[0] for q in p[2]] if len(p) > 2 else [p[0]])} | {engine['js'], engine['wasm']}  # named by content: a new version can be uploaded beside the running one, its index last
for f in os.listdir(O):
    if (f.startswith(('w-', 'engine-')) and f not in keep) or f in ('index.json', 'engine.js', 'engine.wasm') or f.startswith(('core', 'light-')): os.remove(f'{O}/{f}')
mb = lambda s: sum(p[1] for p in sets[s]['parts']) / 1e6
print(', '.join(f'{s} {mb(s):.1f}' for s in sets), f'MB; engine {packed / 1e6:.1f} MB')
for k in tiers: print(f'tier {k}: {sum(mb(s) for s in index["tiers"][k]) + packed / 1e6:.1f} MB before one enters, {mb(f"more{k}"):.1f} MB after it, {mb(f"near{k}"):.1f} MB in {len(sets[f"near{k}"]["files"])} pieces for those who walk everywhere')
