"""Packs what the browser reads into build-web/site: the cooked world of every tier (morningside --cook), pictures at the size a tier shows, light, people, sounds. world.json names it all.

A set is a list of files in parts of at most 8 MB, named by their content: hosts limit the size of a file, a part that has not changed is not downloaded twice, and a new version can be uploaded beside the running one, world.json last."""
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
        im = Image.open(p); w, h = im.size; k = max(1, w // most); return im.convert('RGBA' if im.mode == 'RGBA' else 'RGB').resize((w // k, h // k), Image.BOX) if k > 1 else im.convert('RGBA' if im.mode == 'RGBA' else 'RGB')
    a = cached(('colour', stamp(p), most, q), lambda: webp(small().convert('RGB'), q)); im = Image.open(p)
    if im.mode != 'RGBA' or im.getextrema()[3][0] == 255: return PICTURE, a, None, ONCE
    return WITHALPHA, a, cached(('alpha', stamp(p), most, q), lambda: webp(small().getchannel('A').convert('RGB'), 88)), ONCE
def exact(p, most):  # numbers in a picture (distances): nothing may be smoothed or lost
    def make():
        im = Image.open(p).convert('RGB'); k = max(1, im.size[0] // most); im = im.resize((im.size[0] // k, im.size[1] // k), Image.NEAREST); b = io.BytesIO(); im.save(b, 'WEBP', lossless=True, quality=100, method=6); return b.getvalue()
    return PICTURE, cached(('exact', stamp(p), most), make), None, ONCE
def under(d, skip=()): return [os.path.relpath(os.path.join(a, f), R) for a, _, b in sorted(os.walk(os.path.join(R, d))) for f in sorted(b) if not f.endswith(skip)]
def base():
    for f in under('shaders') + ['assets/ui/font.json', 'assets/type/print.bin', 'assets/type/art.txt', 'assets/world/sprigs.bin', 'assets/textures/rooms/rooms.txt', 'assets/birds/birds.bin', 'assets/dogs/dogs.bin']: yield f, lambda f=f: deflate(f'{R}/{f}', OPEN if f.startswith('shaders') or f.startswith('assets/ui') else ONCE)
    for f in ('assets/light/open.pak', 'assets/world/nav.bin', 'assets/world/doors.txt'): yield f, lambda f=f: deflate(f'{R}/{f}', OPEN)
    for f in ('assets/ui/font.png', 'assets/type/print.png', 'assets/type/art0.png'): yield f, lambda f=f: exact(f'{R}/{f}', 4096)
def pictures(size):
    d = 'assets/textures'
    for f in sorted(os.listdir(f'{R}/{d}')):
        if f.endswith('.jpg'): yield f'{d}/{f}', lambda f=f: picture(f'{R}/{d}/{f}', size, 72 if f.endswith('_n.jpg') else 74 if f.endswith('_c.jpg') else 60)
        elif f.endswith('.png'): yield f'{d}/{f}', lambda f=f: picture(f'{R}/{d}/{f}', min(size, 1024), 74)
    for f in sorted(os.listdir(f'{R}/{d}/rooms')):
        half = min(512, size); p = f'{R}/{d}/rooms/{f}'
        if f.endswith('.txt'): continue
        yield f'{d}/rooms/{f}', lambda f=f, p=p: (exact(p, half if Image.open(p).size[0] > 512 else half // 2) if f.endswith('.png') else picture(p, half if Image.open(p).size[0] > 512 else half // 2, 72))
    for d2, most in (('assets/person', min(1024, size)), ('assets/birds', 512)):
        for f in sorted(os.listdir(f'{R}/{d2}')):
            if f.endswith(('.jpg', '.png')): yield f'{d2}/{f}', lambda f=f, d2=d2, most=most: picture(f'{R}/{d2}/{f}', 4096 if f == 'wings.png' else most, 74)
def halved(p):  # the light of the campus with probes every four metres instead of two (render.cpp: saveVolume): for telephones, a quarter of the size
    def make():
        d = open(p, 'rb').read(); n, st = struct.unpack('<II', d[:8]); raw = np.cumsum(np.frombuffer(zlib.decompress(d[8:]), np.uint8).reshape(st, n // st), axis=1, dtype=np.uint8).T.reshape(-1); nx, ny, nz = struct.unpack('<iii', raw[:12].tobytes()); head = bytearray(raw[:48].tobytes()); cell = struct.unpack_from('<3f', head, 24)
        v = raw[48:].reshape(nz, ny, nx, st).astype(np.uint16); v = np.pad(v, ((0, 0), (0, ny & 1), (0, nx & 1), (0, 0)), 'edge'); v = (v[:, ::2, ::2] + v[:, 1::2, ::2] + v[:, ::2, 1::2] + v[:, 1::2, 1::2] + 2) // 4; struct.pack_into('<iii', head, 0, v.shape[2], v.shape[1], nz); struct.pack_into('<3f', head, 24, cell[0] * 2, cell[1] * 2, cell[2])
        o = np.concatenate([np.frombuffer(bytes(head), np.uint8), v.astype(np.uint8).reshape(-1)]).reshape(-1, st).T; return struct.pack('<II', o.size, st) + zlib.compress(np.diff(o, axis=1, prepend=np.uint8(0)).astype(np.uint8).tobytes(), 9)
    return PLAIN, cached(('halved', stamp(p)), make), None, OPEN
def light(names, half=False):
    for n in names: yield f'assets/light/{n}.pak', lambda n=n: halved(f'{R}/assets/light/{n}.pak') if half and n.startswith('gi0') else deflate(f'{R}/assets/light/{n}.pak', OPEN)
def blocks(tier):
    d = os.path.join(W, f'cooked{tier}'); order = {'world': 0, 'life': 1, 'maps': 2, 'chapel': 3, 'people': 4}
    for f in sorted(os.listdir(d), key=lambda f: (order.get(f[:-4], 9), f)): yield f'cooked/{f}', lambda f=f: deflate(f'{d}/{f}', ONCE)
def sounds():
    for d in ('assets/sound', 'assets/sound_varied'):
        for f in sorted(os.listdir(f'{R}/{d}')) if os.path.isdir(f'{R}/{d}') else []:
            if not f.endswith('.md'): yield f'{d}/{f}', lambda f=f, d=d: deflate(f'{R}/{d}/{f}', OPEN)
def write(items):
    names, makes = zip(*items); parts, files, cur = [], [], bytearray(HEAD)
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get('JOBS', os.cpu_count() or 4))) as pool: made = list(pool.map(lambda f: f(), makes))
    def flush():
        if len(cur) > len(HEAD): n = f'w-{hashlib.sha1(cur).hexdigest()[:12]}.bin'; open(f'{O}/{n}', 'wb').write(cur); parts.append([n, len(cur)]); cur[:] = HEAD
    for path, (kind, a, b, keep) in zip(names, made):
        if len(cur) + len(a) + len(b or b'') > PART: flush()
        e = [path, len(parts), len(cur), len(a), kind, 0, keep]; cur.extend(a)
        if b: e.append([len(cur), len(b)]); cur.extend(b)
        files.append(e)
    flush(); return {'files': files, 'parts': parts}
OVERCAST, ANYHOUR = ['sky_overcast', 'gi0_open', 'gi1_open', 'gi0_overcast', 'gi1_overcast'], ['gi1_sky', 'gi1_lamps', 'sun1', 'gi0_sky', 'gi0_lamps', 'sun0']
sets = {'base': write(base()), 'sound': write(sounds())}; tiers = [k for k in range(3) if os.path.isdir(os.path.join(W, f'cooked{k}'))]; index = {'v': 1, 'tiers': {}, 'later': {}}
for k in tiers:
    size = 512 if k == 0 else 1024; name = f'pictures{size}'; low = 'half' if k == 0 else 'full'
    if name not in sets: sets[name] = write(pictures(size)); sets[f'overcast-{low}'] = write(light(OVERCAST, k == 0)); sets[f'anyhour-{low}'] = write(light(ANYHOUR, k == 0))
    sets[f'tier{k}'] = write(blocks(k)); index['tiers'][k] = [f'tier{k}', 'base', name, f'overcast-{low}']; index['later'][k] = [f'anyhour-{low}']
index['sets'] = sets; engine = {}
for ext in ('js', 'wasm'):
    d = open(f'{W}/engine.{ext}', 'rb').read(); n = f'engine-{hashlib.sha1(d).hexdigest()[:12]}.{ext}'; open(f'{O}/{n}', 'wb').write(d); engine[ext] = n
    if ext == 'wasm': engine['size'] = len(d); packed = len(zlib.compress(d, 9))
index['engine'] = engine; json.dump(index, open(f'{O}/world.json', 'w'), separators=(',', ':'))
keep = {p[0] for s in sets.values() for p in s['parts']} | {engine['js'], engine['wasm']}  # named by content: a new version can be uploaded beside the running one, its index last
for f in os.listdir(O):
    if (f.startswith(('w-', 'engine-')) and f not in keep) or f in ('index.json', 'engine.js', 'engine.wasm') or f.startswith(('core', 'light-')): os.remove(f'{O}/{f}')
mb = lambda s: sum(p[1] for p in sets[s]['parts']) / 1e6
print(', '.join(f'{s} {mb(s):.1f}' for s in sets), f'MB; engine {engine["size"] / 1e6:.1f} MB ({packed / 1e6:.1f} packed)')
for k in tiers: print(f'tier {k}: {sum(mb(s) for s in index["tiers"][k]) + packed / 1e6:.1f} MB before one enters')
