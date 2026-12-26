"""See publish.sh. Every file but index.html lies under a name that says what is in it, or in a folder that does: a page always meets the files it was made with, old or new, and browsers never have to ask again."""
import argparse, hashlib, json, os, re, shutil, sys, zlib
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BUILT = os.path.join(R, 'build-web', 'site'); WEB = os.path.join(R, 'web')
MOST, FILES, STORE, PACK = 25 << 20, 20000, 1e9, 4 << 20  # Cloudflare: bytes of an asset, how many of them (free plan), bytes of a key-value store (free plan); bytes of what we put together for the store
p = argparse.ArgumentParser(); p.add_argument('--server', default='https://campus.morningside.workers.dev/'); p.add_argument('--data', default=''); p.add_argument('--page', default='https://anish.bio/columbia/'); p.add_argument('--out', default=os.path.join(R, 'build-web', 'publish')); p.add_argument('--tiers', default='012'); p.add_argument('--keep', type=int, default=2); p.add_argument('--list-beside', action='store_true'); p.add_argument('--kv', action='store_true'); p.add_argument('--phones-later', action='store_true'); p.add_argument('--no-heads', action='store_true')
a = p.parse_args(); slash = lambda s: s if s.endswith('/') else s + '/'; a.server, a.page = slash(a.server), slash(a.page); a.data = slash(a.data or a.server); SITE, DATA = os.path.join(a.out, 'site'), os.path.join(a.out, 'data'); os.makedirs(SITE, exist_ok=True); os.makedirs(DATA, exist_ok=True)
sha = lambda d: hashlib.sha1(d).hexdigest()
def read(f):
    with open(f, 'rb') as h: return h.read()
def lay(at, d):
    if os.path.exists(at) and os.path.getsize(at) == len(d): return
    os.makedirs(os.path.dirname(at), exist_ok=True)
    with open(at + '.part', 'wb') as h: h.write(d)
    os.replace(at + '.part', at)
def tree(d): return sorted(os.path.relpath(os.path.join(q, f), d) for q, _, fs in os.walk(d) for f in fs)
def folder(d, files):  # the same for a whole folder: its name is made of all that is in it
    h = hashlib.sha1()
    for f in sorted(files): h.update(f.encode() + b'\0' + str(len(files[f])).encode() + b'\0' + files[f])
    name = f'{d}{h.hexdigest()[:10]}'; return name, files

# ---- the big files
world = json.loads(read(f'{BUILT}/world.json')); tiers = [t for t in world['tiers'] if t in a.tiers]
if not tiers: sys.exit(f'build-web/site has no world for tier {a.tiers}')
world['tiers'] = {t: world['tiers'][t] for t in tiers}; world['later'] = {t: world['later'][t] for t in tiers}; far = [k for t in tiers for k in (f'more{t}', f'near{t}')]
used = {s for t in tiers for s in world['tiers'][t] + world['later'][t]} | set(far) | {s for s in ('sound', 'inside') if s in world['sets']}; world['sets'] = {k: v for k, v in world['sets'].items() if k in used}
if a.kv:  # small files put together, neighbours beside each other: [name, bytes, where it begins]
    for s in world['sets'].values():
        run, size = [], 0
        def close():
            global run, size
            if len(run) > 1:
                d = b''.join(read(f'{BUILT}/{q[0]}') for q in run); n = f'p-{sha(d)[:12]}.bin'; lay(f'{DATA}/{n}', d); at = 0
                for q in run: q[0] = n; q.append(at); at += q[1]
            run, size = [], 0
        for q in s['parts']:
            if len(q) > 2 or q[1] > PACK // 2: continue
            if size + q[1] > PACK: close()
            run.append(q); size += q[1]
        close()
def lies(w): return {f for s in w['sets'].values() for q in s['parts'] for f in ([c[0] for c in q[2]] if len(q) > 2 and isinstance(q[2], list) else [q[0]])}
for f in lies(world):
    if f.startswith('p-') or os.path.exists(f'{DATA}/{f}'): continue
    try: os.link(f'{BUILT}/{f}', f'{DATA}/{f}')
    except OSError: shutil.copyfile(f'{BUILT}/{f}', f'{DATA}/{f}')
engine = world['engine']; text = json.dumps(world, separators=(',', ':')).encode(); names = {'world': f'world-{sha(text)[:10]}.json'}; lay(f"{DATA}/{names['world']}", text)
if a.list_beside: lay(f"{SITE}/{names['world']}", text)  # the list lies beside the page as well and is asked for there: when only the engine is new, nothing has to be brought to the store of the big files
if not all(w in read(f'{WEB}/licences.txt').decode() for w in ('GNM Head', 'MediaPipe', 'Lee Perry-Smith', 'Version 2.0, January 2004')): sys.exit('web/licences.txt does not name everybody: tools/licences.sh makes it')
# what the maker of heads fetches once somebody has chosen a photograph (web/ownhead/make.js): packed here, for not every host does it; what is packed already (model.bin, pictures) stays as it is. Beside vision/, so that it goes with it when a version is forgotten
PACKED = ('vision/vision_wasm_module_internal.wasm', 'vision/face_landmarker.task', 'vision/selfie_multiclass_half.tflite', 'ownhead/own.wasm'); parcels = {}
def parcel(f): z = zlib.compress(read(f'{WEB}/{f}'), 9); return f'{os.path.basename(f).split(".")[0]}-{sha(z)[:10]}.bin', z
for d in ('vision', 'bodies'):
    more = {f: parcel(f) for f in PACKED if os.path.exists(f'{WEB}/{f}')} if d == 'vision' else {}
    if 'ownhead/own.wasm' in more and b'wasmBinary' not in read(f'{WEB}/ownhead/own.js').replace(b'wasmBinaryFile', b''): sys.exit('web/ownhead/own.js would fetch own.wasm by itself: build it with tools/ownhead/build.sh')
    n, files = folder(d + '-', {f: read(f'{WEB}/{d}/{f}') for f in tree(f'{WEB}/{d}') if f != 'version' and f'{d}/{f}' not in PACKED} | dict(more.values())); names[d] = n + '/'; parcels |= {f: [f'{n}/{q}', len(z)] for f, (q, z) in more.items()}
    for f, b in files.items(): lay(f'{DATA}/{n}/{f}', b)
shutil.copyfile(f'{R}/server/headers.txt', f'{DATA}/_headers')

# ---- the page
page = {f: read(f'{WEB}/{f}') for f in tree(WEB) if f.split('/')[0] not in ('dev', 'test', 'bodies', 'vision') and '/test/' not in f and f not in parcels}; index = page.pop('index.html').decode()
for f in (engine['js'], engine['wasm']): page[f] = read(f'{BUILT}/{f}')
for f in ('face.bin', 'skin_n.jpg', 'fine_0eye_n.jpg', 'fine_1hair_n.jpg'):  # what all own heads share, made by tools/web_build.sh
    if os.path.exists(f'{BUILT}/ownhead/{f}'): page[f'ownhead/{f}'] = read(f'{BUILT}/ownhead/{f}')
line = re.compile(r'^const BUILT = .*$', re.M); config = page['config.js'].decode(); assert len(line.findall(config)) == 1, 'web/config.js has no line to fill in'
page['config.js'] = line.sub(lambda _: 'const BUILT = ' + json.dumps({'server': a.server, 'data': a.data, 'world': a.page * a.list_beside + names['world'], 'vision': names['vision'], 'bodies': names['bodies'], 'packed': parcels, 'tiers': sorted(map(int, tiers)), 'phones': '0' in tiers and not a.phones_later, 'heads': not a.no_heads}) + ';', config).encode()
here, _ = folder('v/', page)
for f, b in page.items(): lay(f'{SITE}/{here}/{f}', b)
index = re.sub(r'\b(href|src)="([^"]+)"', lambda m: f'{m[1]}="{here}/{m[2]}"' if m[2] in page else m[0], index); index = re.sub(r'content="([^"]+)"', lambda m: f'content="{a.page}{here}/{m[1]}"' if m[1] in page else m[0], index)
index = re.sub(r"'\./([\w.-]+)'", lambda m: f"'./{here}/{m[1]}'" if m[1] in page else m[0], index); origin = re.match(r'https?://[^/]+', a.data)[0]; index = index.replace('<link rel="icon"', f'<link rel="preconnect" href="{origin}" crossorigin><link rel="icon"', 1)
for f in page:  # nothing may still point to where the files were
    if re.search(r'''["'](\./)?''' + re.escape(f) + r'''["']''', index): sys.exit(f'index.html still asks for {f}')
lay(f'{SITE}/index.html.new', index.encode()); os.replace(f'{SITE}/index.html.new', f'{SITE}/index.html')

# ---- what older versions still need: people are walking while a new one comes, and a browser may keep an old index.html for ten minutes
def remember(at, now):
    old = read(at).decode().split('\n') if os.path.exists(at) else []; all = [l for l in old if l and l != now][-a.keep:] if a.keep else []; all.append(now); lay(at + '.new', '\n'.join(all).encode() + b'\n'); os.replace(at + '.new', at); return all
kept = remember(f'{SITE}/v/versions.txt', here[2:])
for d in os.listdir(f'{SITE}/v'):
    if d != 'versions.txt' and d not in kept: shutil.rmtree(f'{SITE}/v/{d}')
need = {'_headers', 'versions.txt'}; older = [l.split() for l in remember(f'{DATA}/versions.txt', f"{names['world']} {names['vision'][:-1]} {names['bodies'][:-1]}")]; now = None
for w, *dirs in older:
    if os.path.exists(f'{DATA}/{w}'): now = {w} | lies(json.loads(read(f'{DATA}/{w}'))) | {f'{d}/{f}' for d in dirs if os.path.isdir(f'{DATA}/{d}') for f in tree(f'{DATA}/{d}')}; need |= now
for f in tree(DATA):
    if f not in need: os.remove(f'{DATA}/{f}')
for d in os.listdir(DATA):
    if os.path.isdir(f'{DATA}/{d}') and not tree(f'{DATA}/{d}'): shutil.rmtree(f'{DATA}/{d}')

# ---- what it comes to
size = lambda d, fs: sum(os.path.getsize(f'{d}/{f}') for f in fs); mb = lambda n: f'{n / 1e6:.1f} MB'; S, D = tree(SITE), [f for f in tree(DATA) if f != '_headers']; most = max(D, key=lambda f: os.path.getsize(f'{DATA}/{f}')); bad = False
print(f'site   {SITE}\n       {len(S)} files, {mb(size(SITE, S))}, of which this version ({here}) {len(page) + 1} files, {mb(sum(map(len, page.values())) + len(index))}; {len(kept)} version(s)')
print(f'data   {DATA}\n       {len(D)} files, {mb(size(DATA, D))}, of which this version {len(now)} files, {mb(size(DATA, now))}; {len(older)} version(s); the largest has {os.path.getsize(f"{DATA}/{most}") / (1 << 20):.1f} MiB')
part = lambda s: sum(q[1] for q in world['sets'][s]['parts'])
for t in tiers: print(f'tier {t}: {mb(sum(part(s) for s in world["tiers"][t]) + engine["size"])} before one enters, {mb(part(f"more{t}"))} while one walks, {mb(part(f"near{t}"))} for who walks everywhere')
if parcels:
    made = [f"{DATA}/{names['vision']}{f}" for f in re.findall(r"'vision/([\w.]+)'", page['ownhead/make.js'].decode()) if f'vision/{f}' not in parcels]; many = sum(q[1] for q in parcels.values()) + sum(map(os.path.getsize, made)) + sum(len(b) for f, b in page.items() if f.startswith('ownhead/')); print(f'a head of one\'s own: {mb(many)} once somebody chooses a photograph'); bad |= many > 27e6
if os.path.getsize(f'{DATA}/{most}') > MOST: bad = True; print(f'TOO LARGE: Cloudflare takes at most 25 MiB in one file, {most} has more')
if a.kv: print(f'For the key-value store: {len(D)} keys (the free plan lets one write 1000 a day), {size(DATA, D) / STORE * 100:.0f} % of the free {STORE / 1e9:.0f} GB' + (': TOO MUCH, leave out a tier (--tiers) or older versions (--keep 0)' if size(DATA, D) > STORE else ''))
elif len(D) > FILES: bad = True; print(f'TOO MANY: the free plan takes {FILES} files, the paid one 100000; --keep 0 leaves out the older versions')
print('Telephones and tablets ' + ('come in.' if '0' in tiers and not a.phones_later else 'are told that their version comes later' + (', with a link to try it all the same.' if '0' in tiers else '.'))); print(f'The page asks {a.server} for people and {a.data} for the world. Data first, then the site: docs/HOSTING.md.'); sys.exit(bad)
