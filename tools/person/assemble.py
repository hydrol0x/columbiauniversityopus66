#!/usr/bin/env python3
"""Puts all finished parts together for the engine.   usage: assemble.py body.npz FINEDIR assets/person      (body.npz of pose.py, FINEDIR as filled by skin.py, tailor.py, shoe.py, extras.py)"""
import sys, os, glob, numpy as np
from PIL import Image
import pack; from skeleton import *
#        picture     parts of it: name in the engine, file, kind
LAYERS = [('head', [('head', 'head', 'flesh')]), ('hands', [('hands', 'hands', 'flesh'), ('hands_summer', 'hands_summer', 'flesh')]), ('hair0', [('hair0', 'hair0', 'hair'), ('hair0top', 'hair0top', 'hair'), ('hair0cap', 'hair0cap', 'hair')]), ('eyes', [('eyes', 'eyes', 'eye'), ('brows', 'brows', 'hair'), ('brows_lash', 'brows_lash', 'hair')]),
          ('tee', [('top_summer', 'tee', 'plain')]), ('jeans', [('legs', 'jeans', 'denim')]), ('hoodie', [('top_autumn', 'hoodie', 'knit')]), ('topb_autumn', [('topb_autumn', 'topb_autumn', 'knit')]), ('puffer', [('top_winter', 'puffer', 'shell')]), ('shoes', [('shoes', 'shoes', 'leather')]), ('cap', [('cap', 'cap', 'knit')])] + [('bag_' + s, [('bag_' + s, 'bag_' + s, 'shell')]) for s in ('summer', 'autumn', 'winter')]
body, fine, out = sys.argv[1:4]; d = np.load(body); parts = []; [os.remove(f) for f in glob.glob(out + '/[0-9][0-9]_*.jpg')]; k = 0; total = [0, 0, 0]
for pic, ps in LAYERS:
    src = pic
    if not os.path.exists('%s/%s_c.png' % (fine, src)): print('not there yet:', pic); continue
    any_ = False
    for name, f, kind in ps:
        if not os.path.exists('%s/%s.npz' % (fine, f)): print('not there yet:', f); continue
        z = np.load('%s/%s.npz' % (fine, f)); lods = [pack.Lod(z['v%d' % i], z['uv%d' % i], z['tri%d' % i], z['w%d' % i], n=z['n%d' % i] if kind in ('flesh', 'hair') and 'n%d' % i in z else None, shade=z['shade%d' % i] if 'shade%d' % i in z else None) for i in range(int(z['n']))]; parts.append((name, k, kind, lods)); any_ = True
    c, n_ = Image.open('%s/%s_c.png' % (fine, src)).convert('RGBA'), Image.open('%s/%s_n.png' % (fine, src)).convert('RGB')
    if src in ('hoodie', 'puffer'): kw = dict(u0=.885, band=.022, long=.235, down=True) if src == 'puffer' else {}; [setattr(l, 'w', pack.sleeves(l.v, l.w, d['joints'])) or pack.evencuff(l, d['joints']) for l in parts[-1][3][:2]]; c, n_ = [Image.fromarray(np.round(np.clip(q, 0, 1) * 255).astype(np.uint8)) for q in pack.cuffs(parts[-1][3][:2], d['joints'], np.asarray(c) / 255., np.asarray(n_) / 255., **kw)]
    c.convert('RGB').save('%s/%02d_%s_c.jpg' % (out, k, ps[0][0]), quality=90, subsampling=0); c.split()[3].save('%s/%02d_%s_h.jpg' % (out, k, ps[0][0]), quality=88); n_.save('%s/%02d_%s_n.jpg' % (out, k, ps[0][0]), quality=90, subsampling=0); k += any_
for name, _, _, ls in parts:      # cuffs that do not tear when the wrist turns
    if name.startswith('top'):
        for l in ls: l.w = pack.sleeves(l.v, l.w, d['joints'])
        if name != 'top_summer' and not name.startswith('topb'): [pack.evencuff(l, d['joints']) for l in ls[:2]]
for name, _, _, ls in parts:
    if name in ('hands_summer', 'top_summer'):
        for l in ls: l.w = pack.shortsleeve(l.v, l.w, d['joints'])
    if name == 'hands_summer': [pack.bared(l, d['joints']) for l in ls]
by = {q[0]: q[3] for q in parts}; skin = pack.Lod(np.zeros((0, 3)), None, None, None, n=0); skin.v, skin.n = [np.concatenate([getattr(by[k][0], a) for k in ('head', 'hands', 'hands_summer')]) for a in 'vn']      # neck and shoulders are in `hands`
for cl, bag in (('top_summer', 'bag_summer'), ('top_autumn', 'bag_autumn'), ('topb_autumn', 'bag_autumn'), ('top_winter', 'bag_winter')):
    if cl in by and bag in by: print(cl, 'pressed by the straps:', [pack.beneath(l, by[bag][min(i, len(by[bag]) - 1)], d['joints'], skin) for i, l in enumerate(by[cl])])
for cl, bag in (('top_summer', 'bag_summer'), ('top_autumn', 'bag_autumn'), ('topb_autumn', 'bag_autumn'), ('top_winter', 'bag_winter')):
    if cl in by and bag in by: print(bag, 'lifted by', [pack.above(b, by[cl][min(i, len(by[cl]) - 1)], d['joints']) for i, b in enumerate(by[bag])], 'mm at most over', cl)
for cl, bag in (('top_summer', 'bag_summer'), ('top_autumn', 'bag_autumn'), ('top_winter', 'bag_winter')):
    if cl in by and bag in by: print(bag, 'bands laid:', [pack.webbing(b, by[cl][min(i, len(by[cl]) - 1)], d['joints'], (14, 8, 4)[min(i, 2)]) for i, b in enumerate(by[bag])])
pack.write(out + '/body.bin', d['joints'], parts); print(k, 'pictures', '%.1f MB' % (sum(os.path.getsize(f) for f in glob.glob(out + '/*')) / 1e6))
