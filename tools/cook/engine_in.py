# engine_in.py BUILD [ENGINE]: lays the engine of ENGINE (BUILD itself unless named) into the page's folder BUILD/site, where tools/web_bundle.py had put the one of its time. When only the engine is new nothing has to be bundled again; without this step the page went on with the old one.
# The shaders go with it: they lie in the world's first file, and a new engine with the old ones drew a white night on telephones (2 January).
import hashlib, json, os, sys, zlib
B, E = sys.argv[1], sys.argv[-1]; O = f'{B}/site'; read = lambda n: open(f'{E}/{n}', 'rb').read()
def put(n, d):      # a new file, never through the old one: it may be the same file as in a folder made for uploading
    if os.path.exists(f'{O}/{n}'): os.remove(f'{O}/{n}')
    open(f'{O}/{n}', 'wb').write(d)
def lay(d, ext): n = f'engine-{hashlib.sha1(d).hexdigest()[:12]}.{ext}'; put(n, d); return n
index = json.load(open(f'{O}/world.json')); old = index['engine']; wasm, press = zlib.compress(read('engine.wasm'), 9), zlib.compress(read('press.wasm'), 9)
new = {**old, 'js': lay(read('engine.js'), 'js'), 'wasm': lay(wasm, 'bin'), 'size': len(wasm)}
if 'press' in old: new['press'] = [lay(press, 'bin'), len(press)]
def shaders(s):      # the same file with this tree's shaders in it, as tools/web_bundle.py lays them (0 as they are, 1 deflated); what else is in it stays. True if one was another
    here = {f'shaders/{n}': open(f'shaders/{n}', 'rb').read() for n in sorted(os.listdir('shaders')) if os.path.isfile(f'shaders/{n}')}; part, size = s['parts'][0][:2]; was = open(f'{O}/{part}', 'rb').read(); had = {f[0]: f for f in s['files']}; assert len(s['parts']) == 1 and len(was) == size
    text = lambda f: (lambda d: zlib.decompress(d) if f[4] else d)(was[f[2]:f[2] + f[3]]); new = [n for n in here if n not in had or text(had[n]) != here[n]]; gone = [n for n in had if n.startswith('shaders/') and n not in here]
    if not new and not gone: return []
    out, files = bytearray(was[:16]), []; rest = [f for f in s['files'] if not f[0].startswith('shaders/')]
    for n in sorted(here): d = zlib.compress(here[n], 9); k = len(d) < len(here[n]) * .97; d = d if k else here[n]; files.append([n, 0, len(out), len(d), int(k), 0, 2]); out += d
    for f in rest: d = was[f[2]:f[2] + f[3]]; files.append([f[0], 0, len(out), *f[3:]]); out += d
    name = f'w-{hashlib.sha1(out).hexdigest()[:12]}.bin'; put(name, bytes(out)); s['files'], s['parts'] = files, [[name, len(out)]]
    if part != name and part not in json.dumps(index): os.remove(f'{O}/{part}')
    return new + gone
changed = shaders(index['sets']['first'])
names = lambda e: {e['js'], e['wasm'], *e.get('press', [])[:1]}; index['engine'] = new; put('world.json', json.dumps(index, separators=(',', ':')).encode())
for n in names(old) - names(new):
    if os.path.exists(f'{O}/{n}'): os.remove(f'{O}/{n}')
print('engine:', 'as before' if names(old) == names(new) else f"{old['wasm']} -> {new['wasm']}", f'{len(wasm) / 1e6:.2f} MB')
print('shaders:', ', '.join(n[8:] for n in changed) or 'as before')
