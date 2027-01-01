"""Packs what the browser reads into build-web/site: the cooked world of every tier (morningside --cook), pictures at the size a tier shows, light, people, sounds. world.json names it all.

A set is a list of files in parts of at most 8 MB, named by their content: hosts limit the size of a file, a part that has not changed is not downloaded twice, and a new version can be uploaded beside the running one, world.json last.
A file of the world that is larger than that is a part of its own, cut into several files: [name, bytes, [[file, bytes], ...]]. tools/publish.sh makes of build-web/site what goes to the hosts."""
import concurrent.futures, hashlib, io, json, os, struct, subprocess, zlib
import pack_rooms
import numpy as np
from PIL import Image
import crowd_fit, door_marks
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = os.path.join(R, 'build-web'); O = os.path.join(W, 'site'); T = os.path.join(W, 'tmp'); os.makedirs(T, exist_ok=True); os.makedirs(O, exist_ok=True)
PART = 8 << 20; HEAD = b'MORNINGSIDE PACK'  # A part must not begin with a picture's first bytes: hosts sniff them and refuse the file.
PLAIN, DEFLATED, PICTURE, PLANES, WITHALPHA, PIECES, PAK, TWICE = range(8); TIGHT, TIGHTPIECES, TIGHTPAK = 10, 11, 12  # what loader-worker.js does with a file; PAK, TWICE: also what the engine would unpack in the page's thread (packWrite in src/render.cpp, face.bin; birds.bin)
ONCE, AGAIN, OPEN = range(3)  # the engine reads it once; it may ask again; the same, and it stays unpacked
def cached(key, make):  # results of slow work, kept under a hash of what went in
    p = os.path.join(T, hashlib.sha1(repr(key).encode()).hexdigest())
    if not os.path.exists(p):
        d = make()
        with open(p + '.part', 'wb') as f: f.write(d)
        os.replace(p + '.part', p)
    return open(p, 'rb').read()
try: from zopfli.zlib import compress as slowly      # pip install zopfli: one or two percent less to wait for, at the price of some minutes the first time
except ImportError: slowly = None
def squeeze(raw): return slowly(raw, numiterations=5) if slowly else zlib.compress(raw, 9)
def stamp(p): s = os.stat(p); return (os.path.relpath(p, R), s.st_size, int(s.st_mtime))
def deflate(p, what=AGAIN, tight=False):      # tight: for what everybody waits for before they enter
    if p.endswith('nav.bin') or p.endswith('.pak') and '/light/' in p and '/sky_' not in p: d = again(p); return PLAIN, d, None, what
    if tight: raw = open(p, 'rb').read(); d = cached(('tight', bool(slowly), hashlib.sha1(raw).hexdigest()), lambda: squeeze(raw)); return (DEFLATED, d, None, what) if len(d) < len(raw) * .97 else (PLAIN, raw, None, what)
    raw = open(p, 'rb').read(); d = cached(('deflate', hashlib.sha1(raw).hexdigest()), lambda: zlib.compress(raw, 9)); return [(DEFLATED, d, None, what) if len(d) < len(raw) * .97 else (PLAIN, raw, None, what)][0]
GEAR = np.random.default_rng(1754).integers(0, 1 << 32, 256, dtype=np.uint64)
def cuts(raw, least=1 << 18, most=3 << 19, bits=18):      # where to cut a large file: where 32 bytes that follow each other give a certain sum, about once in a quarter of a megabyte (half as large as at first: a moved tree makes 18 MB of them new instead of 29, for fifty requests more before entering). So a change makes new only the pieces in which it lies, and whoever was here before fetches those alone
    g = GEAR[np.frombuffer(raw, np.uint8)]; h = np.zeros(len(g), np.uint32)
    for k in range(32): h[k:] += (g[:len(g) - k] << np.uint64(k)).astype(np.uint32)
    out = [0]
    for p in np.flatnonzero(h >> np.uint32(32 - bits) == 0).tolist() + [len(raw)]:
        while p - out[-1] > most: out.append(out[-1] + most)
        if p - out[-1] >= least or p == len(raw) > out[-1]: out.append(p)
    return [bytes(raw[a:b]) for a, b in zip(out, out[1:])]
def pieces(p, what, tight):      # each deflated for itself: that costs less than one in a thousand
    raw = open(p, 'rb').read()
    if len(raw) < 3 << 19: return deflate(p, what, tight)
    return PIECES, [cached(('tight', bool(slowly), hashlib.sha1(r).hexdigest()), lambda: squeeze(r)) if tight else cached(('deflate', hashlib.sha1(r).hexdigest()), lambda: zlib.compress(r, 9)) for r in cuts(raw)], None, what
# The blocks of the world in fewer bytes, bit for bit the same when they are there (src/tight.h): a seventh to a third less than deflate. TIGHT=0: without it, for a page that cannot read it; without the brotli module of Python there is only the old way (pip install brotli).
# The first time that takes half an hour for each tier, later only what has changed. QUICK=1: a tenth of that, for some percent more bytes; what everybody waits for before they enter, and the light, is packed in full all the same.
try: import brotli
except ImportError: brotli = None
TOOL, QUICK = os.path.join(W, 'tight'), os.environ.get('QUICK') == '1'; tighter = brotli is not None and os.environ.get('TIGHT') != '0'
if tighter and (not os.path.exists(TOOL) or os.path.getmtime(TOOL) < max(os.path.getmtime(os.path.join(R, f)) for f in ('src/tight.h', 'src/tight.cpp', 'tools/tight.cpp'))): subprocess.run([os.environ.get('CXX', 'c++'), '-std=c++17', '-O3', '-I' + os.path.join(R, 'src'), os.path.join(R, 'src/tight.cpp'), os.path.join(R, 'tools/tight.cpp'), '-o', TOOL], check=True)
def tightly(raw, whole, window, quick):      # the parts of a file, each packed for itself; none, if it does not come out the same (tools/tight.cpp)
    def make():
        r = subprocess.run([TOOL], input=raw, stdout=subprocess.PIPE); o = [brotli.compress(q, quality=9 if quick else 11, lgwin=window) for q in ([r.stdout] if whole else cuts(r.stdout, 1 << 20, 6 << 20, 20))] if r.returncode == 0 else []; return struct.pack(f'<{len(o) + 1}I', len(o), *map(len, o)) + b''.join(o)
    d = cached(('tightly', whole, window, quick, hashlib.sha1(raw).hexdigest()), make); n = struct.unpack('<I', d[:4])[0]; at, o = 4 + 4 * n, []
    for k in struct.unpack(f'<{n}I', d[4:at]): o.append(d[at:at + k]); at += k
    return o
def world(p, what, tight, tier, before=False):      # a block or a piece of the cooked world, whichever way is shorter. How far the unpacker looks back is the memory that it takes: a megabyte on telephones, four elsewhere, which the bodies of the people need (a tenth less)
    whole = os.path.basename(p).startswith(('square', 'pack')) or os.path.getsize(p) < 3 << 19; raw = open(p, 'rb').read() if tighter and not before else b''; o = tightly(raw, whole, 20 if tier == 0 else 22, QUICK and not tight) if raw else []
    return (deflate if whole else pieces)(p, what, tight) if not o or sum(map(len, o)) > len(zlib.compress(raw, 6)) * .97 else (TIGHT, o[0], None, what) if whole else (TIGHTPIECES, o, None, what)
def lit(d, tier0=False, before=False):      # light, and how open the sky is: numbers as packWrite in src/render.cpp lays them. The helpers unpack them, not the page's own thread, which stood still for half a second over it; with brotli 13 to 21 % fewer bytes. before: as it was until December 2026
    if before: return PLAIN, d, None, OPEN
    o = tightly(d[:8] + zlib.decompress(d[8:]), True, 20 if tier0 else 22, False) if tighter else []
    return (TIGHTPAK, o[0], None, AGAIN) if o and len(o[0]) < len(d) * .97 else (PAK, d, None, AGAIN)
def unpack(p): d = open(p, 'rb').read(); n, st = struct.unpack('<II', d[:8]); return np.cumsum(np.frombuffer(zlib.decompress(d[8:]), np.uint8).reshape(st, n // st), axis=1, dtype=np.uint8).T.reshape(-1), st
def repack(raw, st): o = np.frombuffer(bytes(raw), np.uint8).reshape(-1, st).T; return struct.pack('<II', o.size, st) + squeeze(np.diff(o, axis=1, prepend=np.uint8(0)).astype(np.uint8).tobytes())      # as packWrite in render.cpp
def again(p): return cached(('again', bool(slowly), stamp(p)), lambda: repack(*unpack(p)))      # the program itself packs in haste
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
def first():  # comes with the engine, before everything else: with these the programs are made, which the driver does beside the page, on Windows for longer than the world is on its way
    for f in under('shaders') + ['assets/ui/font.json']: yield f, lambda f=f: deflate(f'{R}/{f}', OPEN)
    yield 'assets/ui/font.png', lambda: exact(f'{R}/assets/ui/font.png', 4096)
def base(low, before=False):
    yield from inside('.plan')
    for f in ['assets/world/sprigs.bin', 'assets/textures/rooms/rooms.txt']: yield f, lambda f=f: deflate(f'{R}/{f}', ONCE)
    p = f'{R}/assets/light/open.pak'; yield 'assets/light/open.pak', lambda: (*lit(quarter(p) if low else again(p), low, before)[:3], OPEN if before else ONCE); yield 'assets/world/doors.txt', lambda: deflate(f'{R}/assets/world/doors.txt', OPEN)
def wanted(low):      # what nobody sees in the first picture, and the engine asks for by its name when it is time: the map for passers-by and for the characters of those who are gone, the maps of the cars
    yield 'assets/world/nav.bin', lambda: deflate(f'{R}/assets/world/nav.bin', OPEN)
    for c in ('sedan', 'suv', 'hatch'): yield f'assets/models/car_{c}.tex', lambda c=c: carMaps(f'{R}/assets/models/car_{c}.tex', low)
def carMaps(p, low):  # the maps of the cars (src/autos.cpp): normals in half floats, 1024 square, then four bytes a dot, 2048 x 1024; telephones get both half as fine
    def make():
        raw, st = unpack(p); n = 1024 * 1024 * 4; f = lambda v: (v[::2, ::2] + v[1::2, ::2] + v[::2, 1::2] + v[1::2, 1::2]) / 4
        a = f(np.frombuffer(raw[:n].tobytes(), np.float16).reshape(1024, 1024, 2).astype(np.float32)).astype(np.float16); b = np.round(f(raw[n:].reshape(-1, 2048, 4).astype(np.float32))).astype(np.uint8); return repack(np.frombuffer(a.tobytes() + b.tobytes(), np.uint8), st)
    return PAK, cached(('cars', stamp(p)), make) if low else again(p), None, ONCE
def heads(size):  # what players' own heads share (src/ownhead.cpp): nobody waits at the door for it, but it is the first thing behind it
    for n, most in {'face.bin': 0, 'skin_n.jpg': min(4096, size * 2), 'fine_0eye_n.jpg': 1024, 'fine_1hair_n.jpg': 1024}.items(): f = f'assets/ownhead/shared/{n}'; yield f, lambda f=f, most=most: picture(f'{R}/{f}', most, 82) if most else (PAK, again(f'{R}/{f}'), None, ONCE)
def pictures(size):
    d = 'assets/textures'
    for f in sorted(os.listdir(f'{R}/{d}')):
        if f.endswith('.jpg'): yield f'{d}/{f}', lambda f=f: picture(f'{R}/{d}/{f}', size, 72 if f.endswith('_n.jpg') else 74 if f.endswith('_c.jpg') else 60)
        elif f.endswith('.png'): yield f'{d}/{f}', lambda f=f: picture(f'{R}/{d}/{f}', min(size, 1024), 74)
    for f in sorted(os.listdir(f'{R}/{d}/rooms')):
        half = min(512, size); p = f'{R}/{d}/rooms/{f}'
        if f.endswith('.txt'): continue
        yield f'{d}/rooms/{f}', lambda f=f, p=p: (exact(p, half if Image.open(p).size[0] > 512 else half // 2) if f.endswith('.png') else picture(p, half if Image.open(p).size[0] > 512 else half // 2, 72))
    for f in under('assets/person'):
        if '/first/' in f or '/face/' in f: continue      # for the desktop alone (src/looks.h); the heads of passers-by (src/face.cpp), whom the browser does not have yet: some thirty megabytes that would come before one enters
        if f.endswith(('.jpg', '.png')): yield f, lambda f=f: picture(f'{R}/{f}', min(1024, size), 74)
def halved(p):  # the light of the campus with probes every four metres instead of two (render.cpp: saveVolume): for telephones, a quarter of the size
    def make():
        d = open(p, 'rb').read(); n, st = struct.unpack('<II', d[:8]); raw = np.cumsum(np.frombuffer(zlib.decompress(d[8:]), np.uint8).reshape(st, n // st), axis=1, dtype=np.uint8).T.reshape(-1); nx, ny, nz = struct.unpack('<iii', raw[:12].tobytes()); head = bytearray(raw[:48].tobytes()); cell = struct.unpack_from('<3f', head, 24)
        v = raw[48:].reshape(nz, ny, nx, st).astype(np.uint16); v = np.pad(v, ((0, 0), (0, ny & 1), (0, nx & 1), (0, 0)), 'edge'); v = (v[:, ::2, ::2] + v[:, 1::2, ::2] + v[:, ::2, 1::2] + v[:, 1::2, 1::2] + 2) // 4; struct.pack_into('<iii', head, 0, v.shape[2], v.shape[1], nz); struct.pack_into('<3f', head, 24, cell[0] * 2, cell[1] * 2, cell[2])
        return repack(np.concatenate([np.frombuffer(bytes(head), np.uint8), v.astype(np.uint8).reshape(-1)]), st)
    return cached(('halved', bool(slowly), stamp(p)), make)
def light(names, half=False, before=False):
    for n in names: yield f'assets/light/{n}.pak', lambda n=n: deflate(f'{R}/assets/light/{n}.pak', OPEN) if n.startswith('sky_') else lit(halved(f'{R}/assets/light/{n}.pak') if half and n.startswith('gi0') else again(f'{R}/assets/light/{n}.pak'), half, before)
def quarter(p):  # how open the sky is over the ground, 32 cm instead of 16
    def make():
        d = open(p, 'rb').read(); n, st = struct.unpack('<II', d[:8]); raw = np.cumsum(np.frombuffer(zlib.decompress(d[8:]), np.uint8).reshape(st, n // st), axis=1, dtype=np.uint8).T.reshape(-1); w, h = struct.unpack('<ii', raw[:8].tobytes()); v = raw[24:24 + w * h].reshape(h, w).astype(np.uint16); v = np.pad(v, ((0, h & 1), (0, w & 1)), 'edge'); v = ((v[::2, ::2] + v[1::2, ::2] + v[::2, 1::2] + v[1::2, 1::2] + 2) // 4).astype(np.uint8)
        o = np.concatenate([np.frombuffer(struct.pack('<ii', v.shape[1], v.shape[0]) + raw[8:24].tobytes(), np.uint8), v.reshape(-1)]); return struct.pack('<II', o.size, 1) + zlib.compress(np.diff(o, prepend=np.uint8(0)).astype(np.uint8).tobytes(), 9)
    return cached(('quarter', stamp(p)), make)
SOON = ['walkring', 'grass', 'horizon', 'copies0', 'copies1', 'copies2', 'copies3', 'walkfar']  # in the order in which the engine takes them (Cook::lates), whichever program has cooked the world
def cooked(tier):  # names of the blocks: those one waits for, those that follow, pieces that come when somebody gets near
    d = os.path.join(W, f'cooked{tier}'); late = open(f'{d}/late.txt').read().split(); late.sort(key=lambda n: SOON.index(n) if n in SOON else len(SOON)); order = {'world.blk': 0, 'walk.blk': 1, 'life.blk': 2, 'maps.blk': 3, 'people.blk': 4, 'turf.blk': 5}; all = sorted((f for f in os.listdir(d) if f.endswith('.blk')), key=lambda f: (order.get(f, 9), f)); near = [f for f in all if f.startswith(('square', 'pack', 'crowns.', 'rainmap.', 'snowmap.', 'seenrest.'))]
    return [f for f in all if f[:-4] not in late and f not in near], [f'{n}.blk' for n in late], near
def blocks(tier, names, tight=False, before=False):
    for f in names: yield f'cooked/{f}', lambda f=f: world(f'{W}/cooked{tier}/{f}', ONCE, tight, tier, before)
def later(size):  # letters, birds and dogs, the map (key M)
    yield 'assets/world/map.bin', lambda: deflate(f'{R}/assets/world/map.bin', ONCE)
    yield 'assets/birds/birds.bin', lambda: (lambda q: (TWICE if q[0] == DEFLATED else q[0], *q[1:]))(deflate(f'{R}/assets/birds/birds.bin', ONCE))
    yield 'assets/dogs/dogs.bin', lambda: deflate(f'{R}/assets/dogs/dogs.bin', ONCE)
    for f in sorted(os.listdir(f'{R}/assets/birds')):
        if f.endswith(('.jpg', '.png')): yield f'assets/birds/{f}', lambda f=f: (*picture(f'{R}/assets/birds/{f}', 4096 if f == 'wings.png' else 512, 74)[:3], OPEN if f.endswith('_h.jpg') else ONCE)      # _h: the plumages of one bird share a mask (render.cpp: loadLayers) and read it one after the other; those that came too late glittered all over
    for f in ('print.bin', 'art.txt'): yield f'assets/type/{f}', lambda f=f: deflate(f'{R}/assets/type/{f}', ONCE)
    for f in ['print.png'] + sorted(f for f in os.listdir(f'{R}/assets/type') if f.startswith(('art', 'pages')) and f.endswith('.png')): yield f'assets/type/{f}', lambda f=f: exact(f'{R}/assets/type/{f}', 4096)
# Heads for passers-by (src/face.cpp, headsBit): for each tier which, in the order in which they come, and how wide their pictures are: colour, own folds, pores, eyes and lashes, strands. The corners of the finest version only for a strong card;
# hair without its finest and without single hairs. The order of the triangles is the same for all and lies in heads.idx. All files of one head in one part
HEADS = {0: ('samira tobin jiwon kwame rosa', 512, 256, 512, 256, 512), 1: ('samira tobin jiwon kwame rosa hugo ife greta wei ravi clara ama felix nadia', 512, 256, 1024, 512, 1024), 2: ('samira tobin jiwon kwame rosa hugo ife greta wei ravi clara ama felix nadia arjun sofia', 1024, 512, 2048, 1024, 2048)}
def crowd(k):
    F = f'{R}/assets/person/face/'; who, col, own, pore, fine, strand = HEADS[k]; skip = 0 if k == 2 else 1; about = {l.split()[0]: l.strip() for l in open(F + 'crowd.txt') if l.strip() and l[0] != '#'}; who = who.split(); at = 'assets/person/face/'
    fit = stamp(f'{R}/tools/crowd_fit.py')
    def pic(n, w, q): return PICTURE, cached(('head', stamp(F + n), w, q, fit * n.endswith('_c.jpg')), lambda: webp((crowd_fit.fairer if n.endswith('_c.jpg') else Image.Image.copy)(Image.open(F + n).convert('RGB')).resize((w, w), Image.LANCZOS if Image.open(F + n).size[0] < w else Image.BOX), q)), None, ONCE
    def apart(p):      # what is in NAME.bin
        r = unpack(p)[0].tobytes(); at_ = 36
        for _ in range(struct.unpack_from('<I', r, 32)[0]): at_ += 1 + r[at_]
        at_ += 60; top, lod = r[8:at_], []
        for _ in range(3): c, n, s, sh = struct.unpack_from('<4I', r, at_); a = at_ + 16; b = a + c * 36; d = b + n * 4; at_ = d + sh * c * 16; lod.append(((c, n, s, sh), r[a:b], r[b:d], r[d:at_]))
        return top, lod
    def pack(piece):      # pieces of numbers of so many bytes each
        def one(raw, st): d = cached(('planes', bool(slowly), hashlib.sha1(raw).hexdigest(), st), lambda: repack(np.frombuffer(raw, np.uint8), st)); return struct.pack('<I', len(d) - 8) + d
        return PLANES, b''.join(one(raw, st) for raw, st in piece if raw), None, ONCE
    order = [i for _, _, i, _ in apart(F + who[0] + '.bin')[1]]
    def skin(n):
        top, lod = apart(F + n + '.bin'); assert [i for _, _, i, _ in lod] == order, n; top = crowd_fit.top(n, top); lod = crowd_fit.corners(n, lod); o = [(b'FACE\3\0\0\0' + top, 1)]
        for j, ((c, m, s, sh), v, _, t) in enumerate(lod): o += [(struct.pack('<4I', c, m, s, sh), 4), (v, 36), (t, 8)] if j >= skip else [(struct.pack('<4I', 0, m, s, 0), 4)]
        return pack(o)
    def hair(n):
        r = unpack(F + n + '_hair.bin')[0].tobytes(); a = 36; o = [(r[:36], 4)]
        for j in range(3):
            c, m, s = struct.unpack_from('<3I', r, a); e = a + 12 + c * 36 + m * 4; z = e + (s + 3 & ~3)
            b = a + 12 + c * 36; o += [(r[a:a + 12], 4), (crowd_fit.hem(n, r[a + 12:b]), 36), (r[b:e], 4), (r[e:z], 1)] if j > 0 else [(struct.pack('<3I', 0, 0, s if j >= skip else 0), 4), (r[e:z] if j >= skip else b'', 1)]; a = z
        return pack(o)
    def beard(n):      # as the hair, and at its end how much of it is chin and lip (tools/person/beards.py)
        r = unpack(F + n + '_beard.bin')[0].tobytes(); a = 36; o = [(r[:36], 4)]
        for j in range(3):
            c, m, s = struct.unpack_from('<3I', r, a); b = a + 12 + c * 36; e = b + m * 4; z = e + (s + 3 & ~3); o += [(r[a:a + 12], 4), (r[a + 12:b], 36), (r[b:e], 4), (r[e:z], 1)] if j > 0 else [(struct.pack('<3I', 0, 0, s if j >= skip else 0), 4), (r[e:z] if j >= skip else b'', 1)]; a = z
        return pack(o + [(r[a:a + 12], 4)])
    yield [(at + 'all.first', lambda: (PLAIN, b'heads', None, ONCE)), (at + 'heads.txt', lambda: (PLAIN, '\n'.join(about[n] for n in who).encode(), None, ONCE)), (at + 'heads.idx', lambda: pack([(b''.join(struct.pack('<I', len(i) // 4) + i for i in order), 4)])), (at + 'skin_n.jpg', lambda: pic('skin_n.jpg', pore, 90)), (at + 'fine_0eye_n.jpg', lambda: pic('fine_0eye_n.jpg', fine, 88)), (at + 'fine_1hair_n.jpg', lambda: pic('fine_1hair_n.jpg', fine, 88)), (at + 'hair_s.png', lambda: strands(F + 'hair_s.png', strand))]
    for n in who: yield [(at + n + '.first', lambda: (PLAIN, b'head', None, ONCE)), (at + n + '.bin', lambda n=n: skin(n)), (at + n + '_hair.bin', lambda n=n: hair(n)), *([(at + n + '_beard.bin', lambda n=n: beard(n))] if os.path.exists(F + n + '_beard.bin') else []), (at + n + '_c.jpg', lambda n=n: pic(n + '_c.jpg', col, 90)), (at + n + '_h.jpg', lambda n=n: pic(n + '_h.jpg', col, 84)), (at + n + '_n.jpg', lambda n=n: pic(n + '_n.jpg', own, 92))]
def strands(p, w): return picture(p, w, 78)
def sounds():
    for d in ('assets/sound', 'assets/sound_varied'):
        for f in sorted(os.listdir(f'{R}/{d}')) if os.path.isdir(f'{R}/{d}') else []:
            if not f.endswith('.md'): yield f'{d}/{f}', lambda f=f, d=d: deflate(f'{R}/{d}/{f}', OPEN)
def inside(what):  # houses one can enter (docs/INTERIORS.md): the plans come with the world, a pack when somebody is near its house
    d = 'assets/inside'
    for f in sorted(os.listdir(f'{R}/{d}')) if os.path.isdir(f'{R}/{d}') else []:
        if f.endswith(what): yield f'{d}/{f}', lambda f=f: deflate(f'{R}/{d}/{f}', OPEN) if what == '.plan' else (PLAIN, open(f'{R}/{d}/{f}', 'rb').read(), None, ONCE)
def gates(k):      # the files that the first picture of a tier waits for, and for which dates (Renderer::gateLists)
    L = open(f'{W}/cooked{k}/gate.txt').read().split('\n'); return [int(d) for d in L[0].split()[1:]], [('cooked/' + q[0], q[1], int(q[2])) for q in (l.split() for l in L[1:]) if q]
def write(items, alone=False, only=None):  # alone: a part for each file
    items = list(items); starts = set()
    if alone == 'group':      # a list for each part
        flat = []
        for q in items: starts.add(len(flat)); flat += q
        items = flat
    names, makes = zip(*items) if items else ((), ()); parts, files, cur = [], [], bytearray(HEAD)
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get('JOBS', os.cpu_count() or 4))) as pool: made = list(pool.map(lambda f: f(), makes))
    def flush():
        if len(cur) == len(HEAD): return
        def put(d):
            n = f'w-{hashlib.sha1(d).hexdigest()[:12]}.bin'
            if only is None: open(f'{O}/{n}', 'wb').write(d)
            return n
        if len(cur) <= PART * 5 // 4: parts.append([put(cur), len(cur)])
        else: size = -(-len(cur) // -(-len(cur) // PART)); cut = [cur[at:at + size] for at in range(0, len(cur), size)]; parts.append(['w-' + hashlib.sha1(cur).hexdigest()[:12], len(cur), [[put(c), len(c)] for c in cut]])
        cur[:] = HEAD
    ends = lambda path: zlib.crc32(path.encode()) % 4 == 0      # so that a thing more or less does not move the ends of all parts that follow
    for nth, (path, (kind, a, b, keep)) in enumerate(zip(names, made)):
        if kind in (PIECES, TIGHTPIECES):
            at = []; flush()
            for q in a: at.append([len(parts), len(cur), len(q)]); cur.extend(q); flush()
            files.append([path, *at[0], kind, 0, keep, 0, at]); continue
        if nth in starts or alone is True or alone != 'group' and len(cur) + len(a) + len(b or b'') > PART: flush()
        e = [path, len(parts), len(cur), len(a), kind, 0, keep]; cur.extend(a)
        if b: e.append([len(cur), len(b)]); cur.extend(b)
        files.append(e)
        if len(cur) > PART // 8 and ends(path): flush()
    flush(); return {'files': files, 'parts': parts}
# The light. One waits only for what the hour needs in which one comes (web/loader.js: hourNeeds): how open every place is and the bounce of the sky; the bounce of the sun from the places next to where it stands, of 21 in all; the lamps when they burn,
# first at half the resolution where a strong device gets more. Everything else follows while one walks, the nearest hours first.
def suns():
    raw = [unpack(f'{R}/assets/light/sun{g}.pak')[0] for g in (0, 1)]; at = []
    for r in raw: n = struct.unpack('<3i', r[:12].tobytes()); n = n[0] * n[1] * n[2]; at.append(48 + (n // 8 // 6 + 1) * 6)
    yield 'cells', np.concatenate([np.frombuffer(struct.pack('<2i', *at), np.uint8)] + [r[:a] for r, a in zip(raw, at)]), 1
    for k in range(21): yield f'{k:02d}', np.concatenate([r[a:].reshape(21, -1)[k] for r, a in zip(raw, at)]), 6
def sunlit(before=False):      # the cells stay as they are: two hundred kilobytes, which the engine wants at once
    for n, r, st in suns(): yield f'assets/light/sun_{n}.pak', lambda n=n, r=r, st=st: (lambda d: (PLAIN, d, None, AGAIN) if n == 'cells' or before else lit(d))(cached(('sun', bool(slowly), hashlib.sha1(r.tobytes()).hexdigest()), lambda: repack(r, st)))
OVERCAST, SKY = ['sky_overcast', 'gi0_open', 'gi1_open', 'gi0_overcast', 'gi1_overcast'], ['gi0_open', 'gi1_open', 'gi0_sky', 'gi1_sky']; LAMP = f'{R}/assets/light/gi0_lamps.pak'
def places(before=False): return [q for q in sunlit(before) if not q[0].endswith('_cells.pak')]
def sky(low, before=False): return [q for q in sunlit() if q[0].endswith('_cells.pak')] + list(light(SKY, low, before))
def lampHalf(before=False): return list(light(['gi1_lamps'], False, before)) + [('assets/light/gi0_lamps_half.pak', lambda: lit(halved(LAMP), True, before))]
sets = {'first': write(first()), 'sound': write(sounds()), 'suns': write(places(), True), 'lamps-half': write(lampHalf()), 'lamps-full': write(light(['gi0_lamps']))}
tiers = [k for k in range(3) if os.path.exists(os.path.join(W, f'cooked{k}', 'late.txt'))]; index = {'v': 1, 'tiers': {}, 'later': {}, 'hour': {}}      # later: the light of the looks as filmed on a grey day; hour: what goes by the clock, lamps in the order in which they come
for k in tiers:
    size = 512 if k == 0 else 1024; name = f'pictures{size}'; low = 'half' if k == 0 else 'full'
    if name not in sets: sets[f'base-{low}'] = write(base(k == 0)); sets[name] = write(pictures(size)); sets[f'overcast-{low}'] = write(light(OVERCAST, k == 0)); sets[f'sky-{low}'] = write(sky(k == 0))
    now, late, near = cooked(k); sets[f'tier{k}'] = write(blocks(k, now, True)); sets[f'more{k}'] = write(list(heads(size)) + list(blocks(k, late)) + list(later(size))); sets[f'near{k}'] = write(list(blocks(k, near)) + list(wanted(k == 0)), True)
    unseen = {n: [px] for n, px in door_marks.marks(f'{R}/assets/world/unseen{k}.txt', f'{W}/cooked{k}').items()}      # a fourth thing in a line of `gate`: it shows nowhere from there, so the door does not wait for it
    index['tiers'][k] = ['first', f'tier{k}', f'base-{low}', name, f'sky-{low}']; days, gate = gates(k); there = {q[0] for q in sets[f'near{k}']['files']}; index.setdefault('gate', {})[k] = [[*q, *unseen[n]] if (n := q[0].split('/')[-1]) in unseen else q for q in gate if q[0] in there]; index['days'] = days;      # gate: of the pieces for those who come near, the ones that the first picture shows
    index['later'][k] = [f'overcast-{low}']; index['hour'][k] = {'suns': 'suns', 'lamps': ['lamps-half'] + (['lamps-full'] if k else [])}
# Whoever has been here has the blocks under the names that their old packing gave them. WAS=world-....json (of the version that is online; several with commas): the same blocks are packed the old way once more, and where that gives a part which that version had, its place there is told as well (known() in web/loader.js). Without it everybody fetches the whole world anew
had = {q[3] if len(q) > 3 else q[0]: q for w in filter(None, os.environ.get('WAS', '').split(',')) for v in json.load(open(w))['sets'].values() for q in v['parts']}
def before(name, items, alone=False):
    o = write(items, alone, only=had); new = {f[0]: f for f in sets[name]['files']}; of = lambda f: [q[0] for q in f[8]] if len(f) > 8 and f[8] else [f[1]]; parts, at, files = [], {}, []
    for f in o['files']:
        if f[0] not in new or not all(o['parts'][k][0] in had for k in of(f)) or [o['parts'][k][0] for k in of(f)] == [sets[name]['parts'][k][0] for k in of(new[f[0]])]: continue
        for k in of(f):
            if k not in at: at[k] = len(parts); parts.append(had[o['parts'][k][0]])
        g = list(f); g[1] = at[g[1]]
        if len(g) > 8 and g[8]: g[8] = [[at[k], a, n] for k, a, n in g[8]]
        files.append(g)
    if files: sets[name]['was'] = {'files': files, 'parts': parts}
if had:
    before('suns', places(True), True); before('lamps-half', lampHalf(True)); before('lamps-full', light(['gi0_lamps'], False, True))
    for low, k in (('half', 0), ('full', 1)):
        if f'sky-{low}' in sets: before(f'base-{low}', base(k == 0, True)); before(f'sky-{low}', sky(k == 0, True)); before(f'overcast-{low}', light(OVERCAST, k == 0, True))
if had and tighter:
    for k in tiers: now, late, near = cooked(k); before(f'tier{k}', blocks(k, now, True, True)); before(f'more{k}', list(heads(512 if k == 0 else 1024)) + list(blocks(k, late, before=True)) + list(later(512 if k == 0 else 1024))); before(f'near{k}', list(blocks(k, near, before=True)) + list(wanted(k == 0)), True)
# interiors: their plans are in the cooked world, their packs are brought when somebody comes near (needInside in web/loader.js)
def pack(f):      # a fifth less to wait for at every door (pack_rooms.py)
    def make(): raw = open(f'{R}/assets/inside/{f}', 'rb').read(); return PLAIN, cached(('room', bool(slowly), hashlib.sha1(raw).hexdigest()), lambda: pack_rooms.tight(raw, squeeze if slowly else None)), None, ONCE
    return make
for k in tiers: sets[f'heads{k}'] = write(list(crowd(k)), 'group')
sets['inside'] = write([(f'inside/{f[:-4]}', pack(f)) for f in sorted(os.listdir(f'{R}/assets/inside')) if f.endswith('.pak')], True)
index['sets'] = sets
def lay(d, ext): n = f'engine-{hashlib.sha1(d).hexdigest()[:12]}.{ext}'; open(f'{O}/{n}', 'wb').write(d); return n
wasm = zlib.compress(open(f'{W}/engine.wasm', 'rb').read(), 9); engine = {'js': lay(open(f'{W}/engine.js', 'rb').read(), 'js'), 'wasm': lay(wasm, 'bin'), 'size': len(wasm), 'packed': 1}; press = zlib.compress(open(f'{W}/press.wasm', 'rb').read(), 9); engine['press'] = [lay(press, 'bin'), len(press)]; packed = len(wasm)  # packed here, for not every host does it
index['made'] = {k: open(p).read().split('\n')[:-1] for k in tiers if os.path.exists(p := os.path.join(W, f'cooked{k}', 'made.txt'))}      # with which compiler, processor and libraries each tier was cooked
index['engine'] = engine; json.dump(index, open(f'{O}/world.json', 'w'), separators=(',', ':'))
keep = {f for s in sets.values() for p in s['parts'] for f in ([q[0] for q in p[2]] if len(p) > 2 else [p[0]])} | {engine['js'], engine['wasm'], engine['press'][0]}  # named by content: a new version can be uploaded beside the running one, its index last
for f in os.listdir(O):
    if (f.startswith(('w-', 'engine-')) and f not in keep) or f in ('index.json', 'engine.js', 'engine.wasm') or f.startswith(('core', 'light-')): os.remove(f'{O}/{f}')
mb = lambda s: sum(p[1] for p in sets[s]['parts']) / 1e6
print(', '.join(f'{s} {mb(s):.1f}' for s in sets), f'MB; engine {packed / 1e6:.1f} MB')
sun1 = max(p[1] for p in sets['suns']['parts']) / 1e6
for k in tiers:
    near = sets[f'near{k}']; at = {f[0]: f for f in near['files']}; size = lambda n: sum(near['parts'][q[0]][1] for q in at[n][8]) if len(at[n]) > 8 else near['parts'][at[n][1]][1]; base = sum(mb(s) for s in index['tiers'][k]) + packed / 1e6; g = [sum(size(n) for n, on, _, *px in index['gate'][k] if '1' in on[j:j + 2] and not px) / 1e6 for j in range(len(index['days']))]; after = [size(q[0]) for q in index['gate'][k] if len(q) > 3]; now = {d: g[max(j for j, q in enumerate(index['days']) if q <= d)] for d in (15, 121, 196, 307, 361)}
    print(f'tier {k}: {base:.1f} MB before one enters, what the first picture shows {", ".join(f"{v:.1f} on day {d}" for d, v in now.items())}, and of the light {2 * sun1:.1f} to {4 * sun1:.1f} by day, {mb("lamps-half"):.1f} by night; {mb(f"more{k}"):.1f} MB after it, {mb(f"near{k}"):.1f} MB in {len(near["files"])} pieces for those who walk everywhere; {len(after)} pieces of the list, {sum(after) / 1e6:.1f} MB, show nowhere and come behind the door' + ('' if after else f' (no table for this world: assets/world/unseen{k}.txt, tools/door_marks.py)'))
