#!/usr/bin/env python3
"""Everybody of the cast in one file for the engine: assets/person/cast.bin and two pictures each, the head and, on one sheet, hands and both ways of wearing the hair. Clothes, shoes and eyes take the player's pictures.
usage: assemble_cast.py BASEDIR FINEDIR assets/person NAME...
'CAST' u16 people u16 pictures; pictures: u8 length and name (a file in assets/person without _c.jpg, or = and the part of the player whose picture it is); people: u32 length, a body as in body.bin with the numbers of these pictures"""
import sys, os, struct, zlib, numpy as np
from PIL import Image
import pack, pose, things, more; from skeleton import *
base, fine, out, who = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]; pics, blobs = [], []; os.makedirs(out + '/cast', exist_ok=True)
for f in [out + '/cast.bin'] + [out + '/cast/' + q for q in os.listdir(out + '/cast')]:      # a file that other work trees share (hard links) is let go of, not written into
    if os.path.exists(f) and os.stat(f).st_nlink > 1: os.remove(f)
def pic(n):
    if n not in pics: pics.append(n)
    return pics.index(n)
CLOTH = [('boxy', 'top_summer', 'plain'), ('straight', 'legs', 'denim'), ('wide', 'legswide', 'denim'), ('crew', 'top_autumn', 'knit'), ('topb_autumn', 'topb_autumn', 'knit'), ('bag_summer', 'bag_summer', 'shell'), ('bag_autumn', 'bag_autumn', 'shell'), ('bag_winter', 'bag_winter', 'shell'), ('cap', 'cap', 'knit'), ('down', 'top_winter', 'shell'), ('shoes', 'shoes', 'leather')]
HEAD = dict(ada=1.05, mei=1.035, ruth=1.03, ines=1.04, kofi=1.065, jun=1., walt=1.04); IN = dict(ada=.008, mei=.007, ruth=.008, ines=.006, kofi=.017, jun=.012, walt=.011); DROP = .015      # a head is 1/7.3 to 1/7.6 of the body and shoulders .26 (women) to .28 (men) of its height: how much larger the head is made, how far each arm goes in and how much the shoulders fall from the neck
def shape(d, parts, k, m):
    """the head larger about its joint, arms and shoulders nearer to the middle, everything that is worn on them with it"""
    J, o = d['joints'].copy(), d['joints'][ID['head']]; h = [i for i, b in enumerate(BONES) if b == 'head' or b[:3] == 'eye' or b == 'hair']; a = [i for i, b in enumerate(BONES) if b[:-2] in ('upperarm', 'upperarm_twist', 'lowerarm', 'lowerarm_twist', 'hand') or b[:5] in ('thumb', 'index', 'finge')]; c = [ID['clavicle_l'], ID['clavicle_r']]
    for l in {id(l): l for p in parts for l in p[3]}.values(): w = l.w; l.v = l.v + (w[:, h].sum(1) * (k - 1))[:, None] * (l.v - o); l.v[:, 1] -= m * (w[:, a].sum(1) + .6 * w[:, c].sum(1)) * np.tanh(l.v[:, 1] / .03); l.v[:, 2] -= DROP * (w[:, a].sum(1) + .5 * w[:, c].sum(1))
    J[h] += (k - 1) * (J[h] - o); J[a, 1] -= m * np.sign(J[a, 1]); J[a, 2] -= DROP; return J
def save(im, stem): im.convert('RGB').save(stem + '_c.jpg', quality=86, subsampling=0); im.split()[3].save(stem + '_h.jpg', quality=88)
for n in who:
    d = pose.bound('%s/%s.npz' % (base, n)); F = '%s/%s/' % (fine, n); parts = []
    def lods(f, uv=(1, 0, 0)): z = np.load(F + f + '.npz'); return [pack.Lod(z['v%d' % i], np.clip(z['uv%d' % i], .003, .997) * uv[0] + [uv[1], uv[2]] if uv[0] != 1 else z['uv%d' % i], z['tri%d' % i], z['w%d' % i], n=z['n%d' % i] if f[:4] in ('hair', 'head', 'hand') and len(z.get('n%d' % i, [])) == len(z['v%d' % i]) else None, shade=z['shade%d' % i] if 'shade%d' % i in z else None) for i in range(int(z['n']))]
    def sheet(q): return [pic('cast/%s%d' % (q, k)) for k in range(SHEET[q])][0] if q in SHEET else 0
    whole = lods; raw = lambda f, uv=(1, 0, 0): more.fall(d, more.bare(whole(f, uv))) if f == 'wide' else more.bare(whole(f, uv)) if f in ('boxy', 'crew', 'wide', 'down') else whole(f, uv); HEM = dict(boxy=-.060, crew=-.050, down=-.050); SHEET = dict(down=1, boxy=3, crew=6, wide=2)      # how many pictures of each cut there are (wear.py), one after the other
    def lods(f, uv=(1, 0, 0)):
        if f == 'straight': return more.slim(d, raw('wide'))
        if f in HEM: r = more.calm(d, more.shorter(d, raw(f, uv), raw('wide'), HEM[f]), f == 'boxy', f != 'down'); return more.banded(d, r, raw('wide')) if f == 'crew' else more.hang(d, r, raw('wide')) if f == 'boxy' else r
        ls = raw(f, uv)
        if f == 'topb_autumn': return more.hood(d, ls, lods('crew'))
        if f[:4] == 'bag_':      # as on the player: straps clear of the cloth, the bands from their lower ends laid anew on it
            top = lods(dict(summer='boxy', autumn='crew', winter='down')[f[4:]]); ls = more.straps(d, ls, top)
        return ls
    h, r = pic('cast/%s_head' % n), pic('cast/%s_rest' % n); parts.append(('head', h, 'flesh', lods('head'))); parts += [(q, r, 'flesh', lods(q, (.5, 0, 0))) for q in ('hands', 'hands_summer')]; parts.append(('legsfit', sheet('wide'), 'denim', more.fitted(d, lods('wide')))); parts += [(q, r, 'hair', lods(q, (.5, .5, .5 * k))) for k in (0, 1) for q in ('hair%d' % k, 'hair%dtop' % k, 'hair%dcap' % k) if os.path.exists(F + q + '.npz')]
    for name, _, kind, ls in parts:      # long hair lies on the back and stays there when the head turns
        if kind == 'hair':
            for l in ls: t = np.clip((d['joints'][ID['neck_01']][2] + .075 - l.v[:, 2]) / .12, 0, 1)[:, None] * .85; l.w = l.w * (1 - t); l.w[:, ID['spine_03']] += t[:, 0]
    parts += [(q, pic('=eyes'), k, lods(q)) for q, k in (('eyes', 'eye'), ('brows', 'hair'), ('brows_lash', 'hair'))]; parts += [(e, sheet('wide' if q == 'straight' else q) or pic('=' + e), k, lods(q)) for q, e, k in CLOTH if q == 'straight' or os.path.exists(F + q + '.npz')]
    parts += [(q, pic('cast/things'), k, l) for q, k, l in things.things(d)]
    q = lods('hands_summer', (.5, 0, 0))[0]; a, b = d['joints'][ID['lowerarm_l']], d['joints'][ID['hand_l']]; q = q.uv[np.argmin(np.linalg.norm(q.v - (a * .65 + b * .35) - [0, .05, 0], axis=1))]      # bare legs take the colour of the forearm
    parts += [(m, dict(things=pic('cast/things'), legs=sheet('wide'), rest=r)[w], k, l) for m, k, w, l in more.more(d, lods('wide'), q)]
    vest = more.sleeveless(d, lods('boxy')); parts += [('topvest', sheet('boxy'), 'plain', vest), ('handsvest', r, 'flesh', more.shouldered(d, lods('hands_summer', (.5, 0, 0)), lods('boxy'), vest))]      # for warm days: no sleeves and the whole arm
    parts += [('sling_' + s_, pic('cast/things'), 'shell', more.sling(d, lods(q))) for q, s_ in (('boxy', 'summer'), ('crew', 'autumn'), ('down', 'winter'))]
    c = more.coat(d, lods('crew'), lods('bag_autumn')); parts += [('coatup', sheet('crew'), 'knit', c[0]), ('coat', pic('cast/things'), 'knit', c[1])]; parts.append(('jacket', sheet('crew'), 'knit', more.jacket(d, lods('crew'), lods('bag_autumn'), lods('boxy')))); parts += [('scarf_' + s_, pic('cast/things'), 'knit', more.scarf(d, lods(q), c[0][0] if s_ == 'autumn' else lods(q)[0])) for q, s_ in (('crew', 'autumn'), ('down', 'winter'))]
    parts += [('collarfold', sheet('crew'), 'knit', more.collar(d, lods('crew'), True, .16)), ('collarup', sheet('crew'), 'knit', more.collar(d, lods('crew'), False, .05)), ('jcollarfold', sheet('crew'), 'knit', more.collar(d, lods('crew'), True, .62)), ('jcollarup', sheet('crew'), 'knit', more.collar(d, lods('crew'), False, .62)), ('collarwinter', sheet('down'), 'shell', more.collar(d, lods('down'), False, .05))]
    save(Image.open(F + 'head_c.png').convert('RGBA'), '%s/cast/%s_head' % (out, n)); Image.open(F + 'head_n.png').convert('RGB').save('%s/cast/%s_head_n.jpg' % (out, n), quality=86, subsampling=0); N = Image.open(F + 'hands_c.png').width; half = lambda f, m: Image.open(F + f).convert(m).resize((N // 2, N // 2), Image.BOX)
    c = Image.new('RGBA', (N, N), (128, 128, 128, 255)); c.paste(half('hands_c.png', 'RGBA'), (0, 0)); [c.paste(half('hair%d_c.png' % k, 'RGBA'), (N // 2, k * N // 2)) for k in (0, 1) if os.path.exists(F + 'hair%d_c.png' % k)]; [c.paste((0, 0, 0, 0), (N // 2, k * N // 2, N // 2 + N // 8, k * N // 2 + N // 64)) for k in (0, 1)]; save(c, '%s/cast/%s_rest' % (out, n)); c = Image.new('RGB', (N, N), (128, 128, 128)); c.paste(half('hands_n.png', 'RGB'), (0, 0)); [c.paste(half('hair%d_n.png' % k, 'RGB'), (N // 2, k * N // 2)) for k in (0, 1) if os.path.exists(F + 'hair%d_n.png' % k)]; c.save('%s/cast/%s_rest_n.jpg' % (out, n), quality=86, subsampling=0)
    for name, _, _, ls in parts:      # hems, now that nothing is changed any more
        if name in ('top_summer', 'topvest', 'top_autumn', 'top_winter', 'coatup', 'jacket', 'legs', 'legswide', 'legsshort', 'legsfit'): ls[:] = [more.hem(l) if i < 2 else l for i, l in enumerate(ls)]
    for name, _, _, ls in parts:      # a short sleeve and the arm in it move as one, as on the player (their upper arms differ from the player's by 9 mm at most)
        if name in ('hands_summer', 'handsvest', 'top_summer'): [setattr(l, 'w', pack.shortsleeve(l.v, l.w, d['joints'])) for l in ls]
        if name in ('top_autumn', 'top_winter', 'jacket', 'coatup'):      # as on the player: cuffs that do not tear, their edge even
            for i, l in enumerate(ls): l.w = pack.sleeves(l.v, l.w, d['joints']); i < 2 and pack.evencuff(l, d['joints'])
        if name == 'hands_summer': [pack.bared(l, d['joints']) for l in ls]
        if name == 'hands':      # the chest under the collar is left out: in somebody who leans forward it came through the shirt
            nx = d['joints'][ID['neck_01']]; tops = [np.load(F + q + '.npz')['v0'] for q in ('boxy', 'crew', 'down') if os.path.exists(F + q + '.npz')]; front = min(t[(np.abs(t[:, 1]) < .03) & (t[:, 0] > nx[0]), 2].max() for t in tops); back = min(t[(np.abs(t[:, 1]) < .03) & (t[:, 0] < nx[0]), 2].max() for t in tops); side = min(t[(np.abs(t[:, 1]) > .05) & (np.abs(t[:, 1]) < .11), 2].max() for t in tops)
            for i, l in enumerate(ls):
                k = np.clip(np.abs(l.v[:, 1]) / .09, 0, 1); at = np.where(l.v[:, 0] < nx[0] - .015, back, front) * (1 - k) + side * k; under = np.clip((at - .006 - l.v[:, 2]) / .015, 0, 1) * (np.abs(l.v[:, 1]) < .24) * (l.v[:, 2] > 1.2); l.v = l.v - pack.normals(l.v, l.tri) * (under * (.003, .012, .016)[i])[:, None]      # and what is left lies deeper, more so where triangles are large
                low = (l.v[:, 2] < front * (1 - k) + side * k - .040) & (np.abs(l.v[:, 1]) < .24) & (l.v[:, 2] > 1.2); low |= (l.v[:, 0] < nx[0] - .015) & (l.v[:, 2] < back * (1 - k) + side * k - .032) & (np.abs(l.v[:, 1]) < .12) & (l.v[:, 2] > 1.2); l.tri = l.tri[~low[l.tri].all(1)]
    print('==', n); pack.write(out + '/cast/tmp.bin', shape(d, parts, HEAD.get(n, 1), IN.get(n, 0)), parts); blobs.append(open(out + '/cast/tmp.bin', 'rb').read()); os.remove(out + '/cast/tmp.bin')
things.picture(out + '/cast/things')
for q, k in ((q, k) for q in SHEET for k in range(SHEET[q])): f = '%s/%s%d_' % (sys.argv[2] + '/../pf', q, k); save(Image.open(f + 'c.png').convert('RGBA'), '%s/cast/%s%d' % (out, q, k)); Image.open(f + 'n.png').convert('RGB').save('%s/cast/%s%d_n.jpg' % (out, q, k), quality=88, subsampling=0)
raw = struct.pack('<4sHH', b'CAST', len(blobs), len(pics)) + b''.join(struct.pack('<B', len(p)) + p.encode() for p in pics) + b''.join(struct.pack('<I', len(b)) + b for b in blobs)
a = np.frombuffer(raw + bytes(-len(raw) % 32), np.uint8).reshape(-1, 32); q = a.copy(); q[1:] -= a[:-1]; open(out + '/cast.bin', 'wb').write(struct.pack('<II', a.size, 32) + zlib.compress(q.T.tobytes(), 9))      # packRead() in render.cpp
print(len(blobs), 'people', len(pics), 'pictures %.1f MB' % ((os.path.getsize(out + '/cast.bin') + sum(os.path.getsize(out + '/cast/' + q) for q in os.listdir(out + '/cast'))) / 1e6))
