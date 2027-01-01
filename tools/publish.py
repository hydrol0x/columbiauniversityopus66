"""See publish.sh. Every file but index.html lies under a name that says what is in it, or in a folder that does: a page always meets the files it was made with, old or new, and browsers never have to ask again."""
import argparse, hashlib, json, os, re, shutil, sys, zlib
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BUILT = os.path.join(R, 'build-web', 'site'); WEB = os.path.join(R, 'web')
MOST, FILES, STORE, PACK = 25 << 20, 20000, 1e9, 4 << 20  # Cloudflare: bytes of an asset, how many of them (free plan), bytes of a key-value store (free plan); bytes of what we put together for the store
p = argparse.ArgumentParser(); p.add_argument('--no-photos', action='store_true'); p.add_argument('--server', default='https://campus.morningside.workers.dev/'); p.add_argument('--data', default=''); p.add_argument('--page', default='https://anish.bio/columbia/'); p.add_argument('--out', default=os.path.join(R, 'build-web', 'publish')); p.add_argument('--tiers', default='012'); p.add_argument('--keep', type=int, default=2); p.add_argument('--list-beside', action='store_true'); p.add_argument('--kv', action='store_true'); p.add_argument('--phones-later', action='store_true'); p.add_argument('--no-heads', action='store_true'); p.add_argument('--over', default=''); p.add_argument('--live', action='store_true'); p.add_argument('--code-only', action='store_true'); p.add_argument('--itself', type=int, default=2)
a = p.parse_args(); (a.live or a.code_only) and not a.over and p.error('--live and --code-only go with --over LIST'); slash = lambda s: s if s.endswith('/') else s + '/'; a.server, a.page = slash(a.server), slash(a.page); a.data = slash(a.data or a.server); SITE, DATA = os.path.join(a.out, 'site'), os.path.join(a.out, 'data'); os.makedirs(SITE, exist_ok=True); os.makedirs(DATA, exist_ok=True)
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
world = json.loads(read(f'{BUILT}/world.json')); OVER = ''
if a.over:  # the world stays the one of a version that is online (its list): only what the program needs anew lies beside the page, and nothing is brought to the store
    if not a.data: sys.exit('--over needs --data: where the big files of that version are')
    ours, world = world, json.loads(read(a.over)); OVER = 'beside:d/'; put = lambda d: (lay(f'{SITE}/d/w-{sha(d)[:12]}.bin', d), [f'{OVER}w-{sha(d)[:12]}.bin', len(d)])[1]; whole = lambda s, q: b''.join(read(f'{BUILT}/{c[0]}') for c in (q[2] if len(q) > 2 else [q]))
    extra = [s for s in ours['sets'] if s not in world['sets']]; moved = {f[0] for s in extra for f in ours['sets'][s]['files']}  # sets that the program has since then: shaders and letters, never a piece of the world
    if set(world['sets']) - set(ours['sets']) or any(f.startswith('cooked/') for f in moved): sys.exit('that version has other sets of files: its world does not fit')
    small = [s for s in ours['sets'] if s in extra or s.startswith('base-') or all(f[0].startswith(('shaders/', 'assets/ui/')) for f in ours['sets'][s]['files'])]; new = {}  # shaders and letters are the program's, in whatever set they lie: until 28 December 2026 only a set that the other version did not have was taken, and changed shaders stayed behind
    def packed(them):  # some files of ours as one pack: files and part, as tools/web_bundle.py writes them
        d, files = bytearray(b'MORNINGSIDE PACK'), []
        for f, (s, e) in them.items():
            b = whole(s, ours['sets'][s]['parts'][e[1]]); q = [e[0], 0, len(d), *e[3:7]]; d += b[e[2]:e[2] + e[3]]
            if len(e) > 7: q.append([len(d), e[7][1]]); d += b[e[7][0]:sum(e[7])]
            files.append(q)
        return files, put(bytes(d))
    for s in world['sets']:  # what is there under one name only on one side
        o, w = ({f[0]: f for f in v['sets'][s]['files'] if not a.code_only or not f[0].startswith('cooked/')} for v in (ours, world)); gone = set(w) - set(o) - (moved if s in small else set()); fresh = set(o) - set(w)
        if gone or (fresh and s not in small and not all(f.startswith('assets/ownhead/') for f in fresh)): sys.exit(f'{s}: {sorted(gone | fresh)[:5]} differ from that version: its world does not fit')
        if s in small or not fresh: continue
        them = {f: (s, o[f]) for f in sorted(fresh)}
        if s.startswith('more'):  # the first thing behind the door
            files, part = packed(them); w = world['sets'][s]; w['files'] = files + [[f[0], f[1] + 1, *f[2:]] for f in w['files']]; w['parts'] = [part] + w['parts']
        else: new |= them
    for s in small: world['sets'][s] = {'files': ours['sets'][s]['files'], 'parts': [put(whole(s, q)) for q in ours['sets'][s]['parts']]}  # shaders, letters, plans
    world['engine'] = ours['engine']
    if new: files, part = packed(new); world['sets']['heads'] = {'files': files, 'parts': [part]}
    for t in world['tiers']: world['tiers'][t] = [s for s in ours['tiers'].get(t, []) if s in extra] + world['tiers'][t]; new and world['tiers'][t].insert(-1, 'heads')  # the last is the light of the sky, which web/loader.js lets go once it is read
tiers = [t for t in world['tiers'] if t in a.tiers]
if not tiers: sys.exit(f'build-web/site has no world for tier {a.tiers}')
world['tiers'] = {t: world['tiers'][t] for t in tiers}; world['later'] = {t: world['later'][t] for t in tiers}; world['hour'] = {t: world['hour'][t] for t in tiers}; far = [k for t in tiers for k in (f'more{t}', f'near{t}')]
used = {s for t in tiers for s in world['tiers'][t] + world['later'][t] + [world['hour'][t]['suns']] + world['hour'][t]['lamps']} | set(far) | {s for s in ('sound', 'inside') if s in world['sets']}; world['sets'] = {k: v for k, v in world['sets'].items() if k in used}
if a.kv:  # small files put together, neighbours beside each other: [name, bytes, where it begins, the name of its own content]
    for s in world['sets'].values():
        run, size = [], 0
        def close():
            global run, size
            if len(run) > 1:
                d = b''.join(read(f'{BUILT}/{q[0]}') for q in run); n = f'p-{sha(d)[:12]}.bin'; lay(f'{DATA}/{n}', d); at = 0
                for q in run: own = q[0]; q[0] = n; q += [at, own]; at += q[1]      # own: under that name the browser keeps it, for the name of the whole changes with each of them
            run, size = [], 0
        for q in s['parts']:
            if len(q) > 2 or q[1] > PACK // 2: continue
            if size + q[1] > PACK: close()
            run.append(q); size += q[1]
        close()
def lies(w): return {f for s in w['sets'].values() for q in s['parts'] for f in ([c[0] for c in q[2]] if len(q) > 2 and isinstance(q[2], list) else [q[0]])}
for f in () if OVER else lies(world):
    if f.startswith('p-') or os.path.exists(f'{DATA}/{f}'): continue
    try: os.link(f'{BUILT}/{f}', f'{DATA}/{f}')
    except OSError: shutil.copyfile(f'{BUILT}/{f}', f'{DATA}/{f}')
engine = world['engine']; text = json.dumps(world, separators=(',', ':')).encode(); names = {'world': f'world-{sha(text)[:10]}.json'}; lay(f"{SITE if OVER else DATA}/{names['world']}", text)
if a.list_beside: lay(f"{SITE}/{names['world']}", text)  # the list lies beside the page as well and is asked for there: when only the engine is new, nothing has to be brought to the store of the big files
if not all(w in read(f'{WEB}/licences.txt').decode() for w in ('GNM Head', 'MediaPipe', 'Lee Perry-Smith', 'Version 2.0, January 2004')): sys.exit('web/licences.txt does not name everybody: tools/licences.sh makes it')
# what the maker of heads fetches once somebody has chosen a photograph (web/ownhead/make.js): packed here, for not every host does it; what is packed already (model.bin, pictures) stays as it is. Beside vision/, so that it goes with it when a version is forgotten
PACKED = ('vision/vision_wasm_module_internal.wasm', 'vision/face_landmarker.task', 'vision/selfie_multiclass_half.tflite', 'ownhead/own.wasm'); parcels = {}
RAW = ('vision/face_landmarker.task',)  # the older way to a face (web/avatar.js) reads it as it is: with --no-heads, and on devices that cannot make a whole head
def parcel(f): z = zlib.compress(read(f'{WEB}/{f}'), 9); return f'{os.path.basename(f).split(".")[0]}-{sha(z)[:10]}.bin', z
if not a.no_photos and not os.path.exists(f'{WEB}/vision/vision_bundle.mjs'): sys.exit('web/vision is missing: tools/fetch_vision.sh, or --no-photos')
for d in ('vision', 'bodies'):
    more = {f: parcel(f) for f in PACKED if os.path.exists(f'{WEB}/{f}')} if d == 'vision' else {}
    if 'ownhead/own.wasm' in more and b'wasmBinary' not in read(f'{WEB}/ownhead/own.js').replace(b'wasmBinaryFile', b''): sys.exit('web/ownhead/own.js would fetch own.wasm by itself: build it with tools/ownhead/build.sh')
    n, files = folder(d + '-', {f: read(f'{WEB}/{d}/{f}') for f in tree(f'{WEB}/{d}') if f != 'version' and (f'{d}/{f}' not in PACKED or f'{d}/{f}' in RAW)} | dict(more.values())); names[d] = n + '/'; files = {f[:-4] + '.js' if OVER and f.endswith('.mjs') else f: b for f, b in files.items()}; parcels |= {f: [f'{OVER}{n}/{q}', len(z)] for f, (q, z) in more.items()}
    for f, b in files.items(): lay(f'{SITE}/d/{n}/{f}' if OVER else f'{DATA}/{n}/{f}', b)
shutil.copyfile(f'{R}/server/headers.txt', f'{DATA}/_headers')

# ---- the page
page = {f: read(f'{WEB}/{f}') for f in tree(WEB) if f.split('/')[0] not in ('dev', 'test', 'bodies', 'vision') and '/test/' not in f and f not in parcels}; index = page.pop('index.html').decode()
if OVER: page = {f: b.replace(b'vision_bundle.mjs', b'vision_bundle.js') if f.endswith('.js') else b for f, b in page.items()}  # the host of the page, not our store, hands it out now, and not every host knows what .mjs is
for f in (engine['js'], engine['wasm'], *(engine['press'][:1] if 'press' in engine else [])): page[f] = read(f'{BUILT}/{f}')
for f in ('face.bin', 'skin_n.jpg', 'fine_0eye_n.jpg', 'fine_1hair_n.jpg'):  # what all own heads share, made by tools/web_build.sh
    if os.path.exists(f'{BUILT}/ownhead/{f}'): page[f'ownhead/{f}'] = read(f'{BUILT}/ownhead/{f}')
line = re.compile(r'^const BUILT = .*$', re.M); config = page['config.js'].decode(); assert len(line.findall(config)) == 1, 'web/config.js has no line to fill in'
page['config.js'] = line.sub(lambda _: 'const BUILT = ' + json.dumps({'server': a.server, 'data': a.data, 'world': 'beside:' * bool(OVER) + a.page * a.list_beside + names['world'], 'vision': OVER + names['vision'], 'bodies': OVER + names['bodies'], **({'space': 'try', 'locked': True} if OVER and not a.live else {}), 'packed': parcels, 'tiers': sorted(map(int, tiers)), 'phones': '0' in tiers and not a.phones_later, 'heads': not a.no_heads, **({'photos': False} if a.no_photos else {}), 'itself': a.itself}) + ';', config).encode()
here, _ = folder('v/', page)
for f, b in page.items(): lay(f'{SITE}/{here}/{f}', b)
index = re.sub(r'\b(href|src)="([^"]+)"', lambda m: f'{m[1]}="{here}/{m[2]}"' if m[2] in page else m[0], index); index = re.sub(r'content="([^"]+)"', lambda m: f'content="{a.page}{here}/{m[1]}"' if m[1] in page else m[0], index)
# the list of the world comes with the page's own scripts and not only once they run and have looked at the graphics card (web/loader.js, list: the same address in the same way, so it is asked for once)
early = f'<link rel="preload" as="fetch" type="application/json" href="{names["world"] if OVER else (a.page if a.list_beside else a.data) + names["world"]}" crossorigin>'
index = re.sub(r"'\./([\w.-]+)'", lambda m: f"'./{here}/{m[1]}'" if m[1] in page else m[0], index); origin = re.match(r'https?://[^/]+', a.data)[0]; index = index.replace('<link rel="icon"', f'<link rel="preconnect" href="{origin}" crossorigin>{early}<link rel="icon"', 1)
for f in page:  # nothing may still point to where the files were
    if re.search(r'''["'](\./)?''' + re.escape(f) + r'''["']''', index): sys.exit(f'index.html still asks for {f}')
if OVER and not a.live: index = index.replace('<link rel="icon"', '<meta name="robots" content="noindex, nofollow, noarchive"><meta name="referrer" content="no-referrer"><link rel="icon"', 1)
lay(f'{SITE}/index.html.new', index.encode()); os.replace(f'{SITE}/index.html.new', f'{SITE}/index.html')

def remember(at, now, keep):
    old = read(at).decode().split('\n') if os.path.exists(at) else []; all = [l for l in old if l and l != now][-keep:] if keep else []; all.append(now); lay(at + '.new', '\n'.join(all).encode() + b'\n'); os.replace(at + '.new', at); return all
if OVER:
    kept = remember(f'{SITE}/v/versions.txt', here[2:], a.keep if a.live else 0); now = {'v/versions.txt', names['world']} | {q[0][len('beside:'):] for s in world['sets'].values() for q in s['parts'] if q[0].startswith(OVER)} | {f'd/{d}/{f}' for d in (names['vision'][:-1], names['bodies'][:-1]) for f in tree(f'{SITE}/d/{d}')} | {f'{here}/{f}' for f in page} | {'index.html'}
    for f in tree(SITE):  # live: who is walking while this one comes still needs the page of before, and what lies beside it under names of their own stays
        if f not in now and not (a.live and (f.split('/')[1] in kept if f.startswith('v/') else f.startswith(('d/', 'world-')))): os.remove(f'{SITE}/{f}')
    big = max(now, key=lambda f: os.path.getsize(f'{SITE}/{f}')); all_ = sum(os.path.getsize(f'{SITE}/{f}') for f in now); print(f'site   {SITE}\n       {len(now)} files, {all_ / 1e6:.1f} MB; the largest is {big}, {os.path.getsize(f"{SITE}/{big}") / 1e6:.1f} MB\n' + (f'THE PAGE FOR EVERYBODY, {here}, over the world of {os.path.basename(a.over)}, which is in the store already; {len(kept) - 1} older version(s) kept: it asks {a.server} for people, {a.data} for the world. Nothing goes to the store.' if a.live else f'A version for trying over the world of {os.path.basename(a.over)}: it asks {a.server} for people, {a.data} for the world, remembers under a name of its own, and search engines are told to pass it by. Nothing goes to the store.')); sys.exit(all_ > 150e6 or os.path.getsize(f'{SITE}/{big}') > 90e6)

# ---- what older versions still need: people are walking while a new one comes, and a browser may keep an old index.html for ten minutes
kept = remember(f'{SITE}/v/versions.txt', here[2:], a.keep)
for d in os.listdir(f'{SITE}/v'):
    if d != 'versions.txt' and d not in kept: shutil.rmtree(f'{SITE}/v/{d}')
need = {'_headers', 'versions.txt'}; older = [l.split() for l in remember(f'{DATA}/versions.txt', f"{names['world']} {names['vision'][:-1]} {names['bodies'][:-1]}", a.keep)]; now = None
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
def near(t):      # the pieces that the first picture shows, on the date that needs most
    s = world["sets"][f"near{t}"]; at = {f[0]: f for f in s["files"]}; days = {}
    for q in world.get("gate", {}).get(t, []):
        n, on = (q, "1") if isinstance(q, str) else (q[0], q[1])
        if n in at:
            f = at[n]; own = {x[0] for x in f[8]} if len(f) > 8 and f[8] else {f[1]}
            for k, c in enumerate(on):
                if c == "1": days.setdefault(k, set()).update(own)
    return max((sum(s["parts"][p][1] for p in o) for o in days.values()), default=0)
for t in tiers: print(f'tier {t}: {mb(sum(part(s) for s in world["tiers"][t]) + engine["size"] + near(t))} before one enters (the light of the hour comes to it), {mb(part(f"more{t}"))} while one walks, {mb(part(f"near{t}"))} for who walks everywhere')
if parcels and not a.no_photos:
    made = [f"{DATA}/{names['vision']}{f}" for f in re.findall(r"'vision/([\w.]+)'", page['ownhead/make.js'].decode()) if f'vision/{f}' not in parcels]; many = sum(q[1] for q in parcels.values()) + sum(map(os.path.getsize, made)) + sum(len(b) for f, b in page.items() if f.startswith('ownhead/')); print(f'a head of one\'s own: {mb(many)} once somebody chooses a photograph'); bad |= many > 27e6
if os.path.getsize(f'{DATA}/{most}') > MOST: bad = True; print(f'TOO LARGE: Cloudflare takes at most 25 MiB in one file, {most} has more')
if a.kv: print(f'For the key-value store: {len(D)} keys (the free plan lets one write 1000 a day), {size(DATA, D) / STORE * 100:.0f} % of the free {STORE / 1e9:.0f} GB' + (': TOO MUCH, leave out a tier (--tiers) or older versions (--keep 0)' if size(DATA, D) > STORE else ''))
elif len(D) > FILES: bad = True; print(f'TOO MANY: the free plan takes {FILES} files, the paid one 100000; --keep 0 leaves out the older versions')
print('Telephones and tablets ' + ('come in.' if '0' in tiers and not a.phones_later else 'are told that their version comes later' + (', with a link to try it all the same.' if '0' in tiers else '.'))); print(f'The page asks {a.server} for people and {a.data} for the world. Data first, then the site: docs/HOSTING.md.'); sys.exit(bad)
