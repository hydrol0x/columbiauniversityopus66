# engine_in.py BUILD [ENGINE]: lays the engine of ENGINE (BUILD itself unless named) into the page's folder BUILD/site, where tools/web_bundle.py had put the one of its time. When only the engine is new nothing has to be bundled again; without this step the page went on with the old one.
import hashlib, json, os, sys, zlib
B, E = sys.argv[1], sys.argv[-1]; O = f'{B}/site'; read = lambda n: open(f'{E}/{n}', 'rb').read()
def put(n, d):      # a new file, never through the old one: it may be the same file as in a folder made for uploading
    if os.path.exists(f'{O}/{n}'): os.remove(f'{O}/{n}')
    open(f'{O}/{n}', 'wb').write(d)
def lay(d, ext): n = f'engine-{hashlib.sha1(d).hexdigest()[:12]}.{ext}'; put(n, d); return n
index = json.load(open(f'{O}/world.json')); old = index['engine']; wasm, press = zlib.compress(read('engine.wasm'), 9), zlib.compress(read('press.wasm'), 9)
new = {**old, 'js': lay(read('engine.js'), 'js'), 'wasm': lay(wasm, 'bin'), 'size': len(wasm)}
if 'press' in old: new['press'] = [lay(press, 'bin'), len(press)]
names = lambda e: {e['js'], e['wasm'], *e.get('press', [])[:1]}; index['engine'] = new; put('world.json', json.dumps(index, separators=(',', ':')).encode())
for n in names(old) - names(new):
    if os.path.exists(f'{O}/{n}'): os.remove(f'{O}/{n}')
print('engine:', 'as before' if names(old) == names(new) else f"{old['wasm']} -> {new['wasm']}", f'{len(wasm) / 1e6:.2f} MB')
