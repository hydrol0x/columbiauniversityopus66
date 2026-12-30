#!/usr/bin/env python3
# compare.py A B: numbers of same.h side by side; per function how many places differ by more than a hundred-thousandth, the worst of them, and the middle one of those that differ
import sys, collections
def rd(f): return [l.rstrip('\n') for l in open(f, errors='replace')]
a, b = rd(sys.argv[1]), rd(sys.argv[2]); R = collections.OrderedDict()
if len(a) != len(b): print(f'  {len(a)} and {len(b)} lines')
def split(l):      # name, number, values
    w = l.split(' '); k = len(w)
    while k > 1:
        try: float(w[k - 1]); k -= 1
        except ValueError: break
    return ' '.join(w[:k]), w[k:]
for x, y in zip(a, b):
    n, v = split(x); m, u = split(y); r = R.setdefault(n[:60], [0, 0, 0, '', []]); r[0] += 1
    if n != m or len(v) != len(u): r[1] += 1; r[3] = r[3] or f'{x[:150]}  |  {y[:150]}'; r[2] = float('inf'); continue
    d = 0
    for p, q in zip(v[1:] if len(v) > 1 else v, u[1:] if len(u) > 1 else u):
        p, q = float(p), float(q); e = 0 if p == q or (p != p and q != q) else abs(p - q) / max(1, abs(p), abs(q)); d = max(d, e if e == e else float('inf'))
    if d > 1e-5: r[1] += 1; r[4].append(d); 
    if d > r[2]: r[2] = d; r[3] = f'{x[:150]}  |  {y[:150]}' if d > 1e-5 else r[3]
for n, (c, bad, w, s, l) in R.items():
    if bad or '-v' in sys.argv: print(f'  {n}: {bad} of {c} differ, most {w:.3g}, middle {sorted(l)[len(l) // 2] if l else 0:.3g}   {s}')
