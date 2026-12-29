"""How much of a cooked world is new after a change: python3 tools/cook_diff.py OLD NEW   (two folders of morningside --cook, of one tier).
A piece (square..., pack...) goes by its content, as in the browser's store, whatever number it has; a block goes by its name and content. Sizes are after deflate at its quickest, a little above those of the real packing."""
import concurrent.futures, hashlib, os, re, sys, zlib
def read(d):
    def one(f): b = open(os.path.join(d, f), 'rb').read(); return f, hashlib.sha1(b).hexdigest(), min(len(b), len(zlib.compress(b, 1)))
    with concurrent.futures.ThreadPoolExecutor() as p: return list(p.map(one, sorted(f for f in os.listdir(d) if f.endswith('.blk'))))
old, new = read(sys.argv[1]), read(sys.argv[2]); had = {h for _, h, _ in old}; kinds = {}
for f, h, n in new:
    k = re.sub(r'\d+$', '', f[:-4]); q = kinds.setdefault(k, [0, 0, 0, 0]); q[0] += 1; q[1] += n
    if h not in had: q[2] += 1; q[3] += n
for k, (a, b, c, d) in sorted(kinds.items(), key=lambda q: -q[1][3]): print(f'{k:12s} {c:5d} of {a:5d} files new, {d / 1e6:7.2f} of {b / 1e6:7.2f} MB')
a, b, c, d = (sum(q[j] for q in kinds.values()) for j in range(4)); print(f'{"all":12s} {c:5d} of {a:5d} files new, {d / 1e6:7.2f} of {b / 1e6:7.2f} MB')
