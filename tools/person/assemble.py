#!/usr/bin/env python3
"""Puts all finished parts together for the engine.   usage: assemble.py body.npz FINEDIR assets/person      (body.npz of pose.py, FINEDIR as filled by skin.py, tailor.py, shoe.py, extras.py)"""
import sys, os, glob, numpy as np
from PIL import Image
import pack; from skeleton import *
#        picture     parts of it: name in the engine, file, kind
LAYERS = [('head', [('head', 'head', 'skin')]), ('hands', [('hands', 'hands', 'skin'), ('hands_summer', 'hands_summer', 'skin')]), ('hair0', [('hair0', 'hair0', 'hair'), ('hair0top', 'hair0top', 'hair'), ('hair0cap', 'hair0cap', 'hair')]), ('eyes', [('eyes', 'eyes', 'eye'), ('brows', 'brows', 'hair'), ('brows_lash', 'brows_lash', 'hair')]),
          ('tee', [('top_summer', 'tee', 'plain')]), ('jeans', [('legs', 'jeans', 'denim')]), ('hoodie', [('top_autumn', 'hoodie', 'knit')]), ('topb_autumn', [('topb_autumn', 'topb_autumn', 'knit')]), ('puffer', [('top_winter', 'puffer', 'shell')]), ('shoes', [('shoes', 'shoes', 'leather')]), ('cap', [('cap', 'cap', 'knit')])] + [('bag_' + s, [('bag_' + s, 'bag_' + s, 'shell')]) for s in ('summer', 'autumn', 'winter')]
body, fine, out = sys.argv[1:4]; d = np.load(body); parts = []; [os.remove(f) for f in glob.glob(out + '/[0-9][0-9]_*.jpg')]; k = 0; total = [0, 0, 0]
for pic, ps in LAYERS:
    src = pic
    if not os.path.exists('%s/%s_c.png' % (fine, src)): print('not there yet:', pic); continue
    any_ = False
    for name, f, kind in ps:
        if not os.path.exists('%s/%s.npz' % (fine, f)): print('not there yet:', f); continue
        z = np.load('%s/%s.npz' % (fine, f)); lods = [pack.Lod(z['v%d' % i], z['uv%d' % i], z['tri%d' % i], z['w%d' % i], shade=z['shade%d' % i] if 'shade%d' % i in z else None) for i in range(int(z['n']))]; parts.append((name, k, kind, lods)); any_ = True
    c = Image.open('%s/%s_c.png' % (fine, src)); c.convert('RGB').save('%s/%02d_%s_c.jpg' % (out, k, ps[0][0]), quality=90, subsampling=0); c.split()[3].save('%s/%02d_%s_h.jpg' % (out, k, ps[0][0]), quality=88); Image.open('%s/%s_n.png' % (fine, src)).convert('RGB').save('%s/%02d_%s_n.jpg' % (out, k, ps[0][0]), quality=90, subsampling=0); k += any_
J_, ID = d['joints'], pack.ID
for name, _, _, ls in parts:      # cuffs that do not tear when the wrist turns
    if name.startswith('top'):
        for l in ls: l.w = pack.sleeves(l.v, l.w, J_)
for name, _, _, ls in parts:      # under long sleeves the arm ends inside the cuff: further up it only came through the folds
    if name == 'hands':
        for l in ls:
            for s in ('_l', '_r'): a, b = (J_[ID[q + s]] for q in ('lowerarm', 'hand')); T = ((l.v - a) @ (b - a)) / ((b - a) @ (b - a)); arm = l.w[:, [ID[q + s] for q in ('upperarm', 'upperarm_twist', 'lowerarm', 'lowerarm_twist', 'hand')]].sum(1) > .5; l.tri = l.tri[~(arm & (T < .84))[l.tri].any(1)]
pack.write(out + '/body.bin', d['joints'], parts); print(k, 'pictures', '%.1f MB' % (sum(os.path.getsize(f) for f in glob.glob(out + '/*')) / 1e6))
