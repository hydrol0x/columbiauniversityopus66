"""Puts the folder that "tools/publish.sh --kv" has made into a key-value store of Cloudflare, for an account or a machine that cannot upload assets (docs/HOSTING.md):
    CLOUDFLARE_API_TOKEN=... python3 tools/kv_up.py build-web/publish/data ACCOUNT NAMESPACE [--tidy]
Names say what is in a file, so what is there already is left alone, and after an interruption it goes on where it was. --tidy: takes away what the folder does not have any more."""
import concurrent.futures, json, os, sys, time, urllib.error, urllib.parse, urllib.request
D, account, space = sys.argv[1:4]; BASE = os.environ.get('CLOUDFLARE_API', 'https://api.cloudflare.com/client/v4') + f'/accounts/{account}/storage/kv/namespaces/{space}/'; HEAD = {'Authorization': 'Bearer ' + os.environ['CLOUDFLARE_API_TOKEN']}
def ask(method, path, data=None, kind='application/octet-stream'):
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE + path, data, {**HEAD, **({'Content-Type': kind} if data is not None else {})}, method=method), timeout=300) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            words = e.read().decode(errors='replace')[:300]
            if e.code not in (429, 500, 502, 503, 504) or k == 4: sys.exit(f'{method} {path}: {e.code} {words}')
        except OSError as e:
            if k == 4: sys.exit(f'{method} {path}: {e}')
        time.sleep(3 * 2 ** k)
have, cursor = set(), ''
while True:
    r = ask('GET', 'keys?limit=1000' + (f'&cursor={urllib.parse.quote(cursor)}' if cursor else '')); have |= {k['name'] for k in r['result']}; cursor = (r.get('result_info') or {}).get('cursor')
    if not cursor: break
want = {os.path.relpath(os.path.join(q, f), D) for q, _, fs in os.walk(D) for f in fs} - {'_headers', 'versions.txt'}; new = sorted(want - have, key=lambda f: f.startswith('world-'))  # the list of it all last
print(f'{len(want)} files, {len(new)} of them new, {sum(os.path.getsize(f"{D}/{f}") for f in new) / 1e6:.0f} MB; {len(have - want)} are no longer needed')
def put(f):
    with open(f'{D}/{f}', 'rb') as h: ask('PUT', 'values/' + urllib.parse.quote(f, safe=''), h.read())
with concurrent.futures.ThreadPoolExecutor(6) as pool: list(pool.map(put, [f for f in new if not f.startswith('world-')]))
for f in new:
    if f.startswith('world-'): put(f)
if '--tidy' in sys.argv:
    for f in have - want: ask('DELETE', 'values/' + urllib.parse.quote(f, safe=''))
print('done')
