#!/usr/bin/env python3
"""Which copies of models (leaves, lamps, bushes ...) differ between two worlds: copies_diff.py A B, both written with COPIESTO=FILE while a cooked world is read.
What is strewn should depend on its place alone (rngAt() in core.h): then a moved tree changes the leaves round it and no others."""
import sys, numpy as np
def read(f):
    d, at, o = open(f, 'rb').read(), 0, {}
    while at < len(d):
        name = d[at:at + 60].split(b'\0')[0].decode(); n = int(np.frombuffer(d, 'u4', 1, at + 60)[0]); at += 64
        o.setdefault(name, []).append(np.frombuffer(d, 'V40', n, at)); at += n * 40
    return {k: np.concatenate(v) for k, v in o.items()}
a, b = read(sys.argv[1]), read(sys.argv[2]); rows, total = [], 0
for k in sorted(set(a) | set(b)):
    x, y = (set(q.get(k, np.zeros(0, 'V40')).tolist()) for q in (a, b)); new = y - x; gone = x - y
    if not new and not gone: continue
    p = np.array([np.frombuffer(q, 'f4', 2) for q in new | gone]); mid = np.median(p, 0); far = np.abs(p - mid).max(1)
    rows.append((len(new), k, len(y), mid, np.percentile(far, 90), far.max())); total += len(new)
rows.sort(key=lambda r: -r[0]); print(f'{total} new copies of {sum(map(len, b.values()))}, in {len(rows)} models')
for n, k, m, c, r, x in rows[:40]: print(f'{n:8} of {m:7}  {k:22} round {c[0]:.0f} {c[1]:.0f}, nine in ten within {r:.0f} m, all within {x:.0f} m')
