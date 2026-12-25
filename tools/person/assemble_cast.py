#!/usr/bin/env python3
"""Everybody of the cast in one file for the engine: assets/person/cast.bin and two pictures each, the head and, on one sheet, hands and both ways of wearing the hair. Clothes, shoes and eyes take the player's pictures.
usage: assemble_cast.py BASEDIR FINEDIR assets/person NAME...
'CAST' u16 people u16 pictures; pictures: u8 length and name (a file in assets/person without _c.jpg, or = and the part of the player whose picture it is); people: u32 length, a body as in body.bin with the numbers of these pictures"""
import sys, os, struct, zlib, numpy as np
from PIL import Image
import pack, pose, things, more; from skeleton import *
base, fine, out, who = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]; pics, blobs, faces = [], [], []; os.makedirs(out + '/cast', exist_ok=True)
for f in [out + '/cast.bin'] + [out + '/cast/' + q for q in os.listdir(out + '/cast')]:      # a file that other work trees share (hard links) is let go of, not written into
    if os.path.exists(f) and os.stat(f).st_nlink > 1: os.remove(f)
def pic(n):
    if n not in pics: pics.append(n)
    return pics.index(n)
CLOTH = [('tee', 'top_summer', 'plain'), ('jeans', 'legs', 'denim'), ('hoodie', 'top_autumn', 'knit'), ('topb_autumn', 'topb_autumn', 'knit'), ('bag_summer', 'bag_summer', 'shell'), ('bag_autumn', 'bag_autumn', 'shell'), ('bag_winter', 'bag_winter', 'shell'), ('cap', 'cap', 'knit'), ('puffer', 'top_winter', 'shell'), ('shoes', 'shoes', 'leather')]
HEAD = dict(ada=1.05, mei=1.035, ruth=1.03, ines=1.04, kofi=1.065, jun=1., walt=1.04, theo=1.05, dev=1.045); IN = dict(kofi=.011, jun=.005, walt=.004, theo=.006, dev=.005)      # a head is 1/7.3 to 1/7.6 of the body and shoulders .26 (women) to .28 (men) of its height: how much larger the head is made, and how far each arm goes in
SLOT = ((.5, 0), (.5, .5), (0, .5))      # the ways to wear the hair share the sheet with the hands
def shape(d, parts, k, m):
    """the head larger about its joint, arms and shoulders nearer to the middle, everything that is worn on them with it"""
    J, o = d['joints'].copy(), d['joints'][ID['head']]; h = [i for i, b in enumerate(BONES) if b == 'head' or b[:3] == 'eye' or b == 'hair']; a = [i for i, b in enumerate(BONES) if b[:-2] in ('upperarm', 'upperarm_twist', 'lowerarm', 'lowerarm_twist', 'hand') or b[:5] in ('thumb', 'index', 'finge')]; c = [ID['clavicle_l'], ID['clavicle_r']]
    for l in {id(l): l for p in parts for l in p[3]}.values(): w = l.w; l.v = l.v + (w[:, h].sum(1) * (k - 1))[:, None] * (l.v - o); l.v[:, 1] -= m * (w[:, a].sum(1) + .6 * w[:, c].sum(1)) * np.tanh(l.v[:, 1] / .03)
    J[h] += (k - 1) * (J[h] - o); J[a, 1] -= m * np.sign(J[a, 1]); return J
def save(im, stem): im.convert('RGB').save(stem + '_c.jpg', quality=86, subsampling=0); im.split()[3].save(stem + '_h.jpg', quality=88)
for n in who:
    d = pose.bound('%s/%s.npz' % (base, n)); F = '%s/%s/' % (fine, n); parts = []
    def lods(f, uv=(1, 0, 0)): z = np.load(F + f + '.npz'); return [pack.Lod(z['v%d' % i], np.clip(z['uv%d' % i], .003, .997) * uv[0] + [uv[1], uv[2]] if uv[0] != 1 else z['uv%d' % i], z['tri%d' % i], z['w%d' % i], n=z['n%d' % i] if f[:4] in ('hair', 'head', 'hand') and len(z.get('n%d' % i, [])) == len(z['v%d' % i]) else None, shade=z['shade%d' % i] if 'shade%d' % i in z else None) for i in range(int(z['n']))]
    raw = lods; HEM = dict(tee=-.045, hoodie=-.040, puffer=-.050)
    def lods(f, uv=(1, 0, 0)):
        if f in HEM: return more.shorter(d, raw(f, uv), raw('jeans'), HEM[f])
        ls = raw(f, uv)
        if f[:4] == 'bag_':      # as on the player: straps clear of the cloth, the bands from their lower ends laid anew on it
            top = lods(dict(summer='tee', autumn='hoodie', winter='puffer')[f[4:]]); up = [pack.above(b, top[min(i, len(top) - 1)], d['joints']) for i, b in enumerate(ls)]; print(f, 'lifted by', up, 'bands', [pack.webbing(b, top[min(i, len(top) - 1)], d['joints'], (14, 8, 4)[min(i, 2)]) for i, b in enumerate(ls)])
        return ls
    h, r = pic('cast/%s_head' % n), pic('cast/%s_rest' % n); parts.append(('head', h, 'flesh', lods('head'))); parts += [(q, r, 'flesh', lods(q, (.5, 0, 0))) for q in ('hands', 'hands_summer')]; parts += [(q, r, 'hair', lods(q, (.5, *SLOT[k]))) for k in range(3) for q in ('hair%d' % k, 'hair%dtop' % k, 'hair%dcap' % k) if os.path.exists(F + q + '.npz')]
    for name, _, kind, ls in parts:      # long hair lies on the back and stays there when the head turns
        if kind == 'hair':
            for l in ls: t = np.clip((d['joints'][ID['neck_01']][2] + .075 - l.v[:, 2]) / .12, 0, 1)[:, None] * .85; l.w = l.w * (1 - t); l.w[:, ID['spine_03']] += t[:, 0]
    parts += [(q, pic('=eyes'), k, lods(q)) for q, k in (('eyes', 'eye'), ('brows', 'hair'), ('brows_lash', 'hair'))]; parts += [(e, pic('=' + e), k, lods(q)) for q, e, k in CLOTH if os.path.exists(F + q + '.npz')]
    parts += [(q, pic('cast/things'), k, l) for q, k, l in things.things(d)]
    q = lods('hands_summer', (.5, 0, 0))[0]; a, b = d['joints'][ID['lowerarm_l']], d['joints'][ID['hand_l']]; q = q.uv[np.argmin(np.linalg.norm(q.v - (a * .65 + b * .35) - [0, .05, 0], axis=1))]      # bare legs take the colour of the forearm
    parts += [(m, dict(things=pic('cast/things'), legs=pic('=legs'), rest=r)[w], k, l) for m, k, w, l in more.more(d, lods('jeans'), q)]
    parts.append(('glasses', pic('cast/things'), 'shell', things.glasses(d)))
    parts += [('sling_' + s_, pic('cast/things'), 'shell', more.sling(d, lods(q))) for q, s_ in (('tee', 'summer'), ('hoodie', 'autumn'), ('puffer', 'winter'))]
    c = more.coat(d, lods('hoodie'), lods('bag_autumn')); parts += [('coatup', pic('=top_autumn'), 'knit', c[0]), ('coat', pic('cast/things'), 'knit', c[1])]; parts.append(('jacket', pic('=top_autumn'), 'knit', more.jacket(d, lods('hoodie'), lods('bag_autumn'), lods('tee')))); parts += [('scarf_' + s_, pic('cast/things'), 'knit', more.scarf(d, lods(q), c[0][0] if s_ == 'autumn' else lods(q)[0])) for q, s_ in (('hoodie', 'autumn'), ('puffer', 'winter'))]
    save(Image.open(F + 'head_c.png').convert('RGBA'), '%s/cast/%s_head' % (out, n)); Image.open(F + 'head_n.png').convert('RGB').save('%s/cast/%s_head_n.jpg' % (out, n), quality=86, subsampling=0); N = Image.open(F + 'hands_c.png').width; half = lambda f, m: Image.open(F + f).convert(m).resize((N // 2, N // 2), Image.BOX)
    c = Image.new('RGBA', (N, N), (128, 128, 128, 255)); c.paste(half('hands_c.png', 'RGBA'), (0, 0)); [c.paste(half('hair%d_c.png' % k, 'RGBA'), tuple(int(q * N) for q in SLOT[k])) for k in range(3) if os.path.exists(F + 'hair%d_c.png' % k)]; save(c, '%s/cast/%s_rest' % (out, n)); c = Image.new('RGB', (N, N), (128, 128, 128)); c.paste(half('hands_n.png', 'RGB'), (0, 0)); [c.paste(half('hair%d_n.png' % k, 'RGB'), tuple(int(q * N) for q in SLOT[k])) for k in range(3) if os.path.exists(F + 'hair%d_n.png' % k)]; c.save('%s/cast/%s_rest_n.jpg' % (out, n), quality=86, subsampling=0)
    for name, _, _, ls in parts:      # a short sleeve and the arm in it move as one, as on the player (their upper arms differ from the player's by 9 mm at most)
        if name in ('hands_summer', 'top_summer'): [setattr(l, 'w', pack.shortsleeve(l.v, l.w, d['joints'])) for l in ls]
        if name in ('top_autumn', 'top_winter', 'jacket', 'coatup'):      # as on the player: cuffs that do not tear, their edge even
            for i, l in enumerate(ls): l.w = pack.sleeves(l.v, l.w, d['joints']); i < 2 and pack.evencuff(l, d['joints'])
        if name == 'hands_summer': [pack.bared(l, d['joints']) for l in ls]
        if name == 'hands':      # the chest under the collar is left out: in somebody who leans forward it came through the shirt
            nx = d['joints'][ID['neck_01']]; tops = [np.load(F + q + '.npz')['v0'] for q in ('tee', 'hoodie', 'puffer') if os.path.exists(F + q + '.npz')]; front = min(t[(np.abs(t[:, 1]) < .03) & (t[:, 0] > nx[0]), 2].max() for t in tops); side = min(t[(np.abs(t[:, 1]) > .05) & (np.abs(t[:, 1]) < .11), 2].max() for t in tops)
            for l in ls: k = np.clip(np.abs(l.v[:, 1]) / .09, 0, 1); low = (l.v[:, 2] < front * (1 - k) + side * k - .040) & (np.abs(l.v[:, 1]) < .24) & (l.v[:, 2] > 1.2); l.tri = l.tri[~low[l.tri].all(1)]
    print('==', n); J = shape(d, parts, HEAD.get(n, 1), IN.get(n, 0)); o = d['joints'][ID['head']]; c_, t_, k_, _ = o + HEAD.get(n, 1) * (d['vp'][d['marks']] - o); e_ = J[ID['eye_l']]; faces.append('%s ' % n + ' '.join('%.4f' % q for q in (*(e_ + [0, 0, .022]), *(c_ + [0, 0, .022]), t_[0], t_[2] + .022, k_[0], k_[2] + .022))); pack.write(out + '/cast/tmp.bin', J, parts); blobs.append(open(out + '/cast/tmp.bin', 'rb').read()); os.remove(out + '/cast/tmp.bin')
things.picture(out + '/cast/things'); open(out + '/cast/faces.txt', 'w').write('\n'.join(faces) + '\n')      # where in the face things are, for person.vert and person.frag: eye, corner of the mouth, tip of the nose (x, z), chin (x, z)
raw = struct.pack('<4sHH', b'CAST', len(blobs), len(pics)) + b''.join(struct.pack('<B', len(p)) + p.encode() for p in pics) + b''.join(struct.pack('<I', len(b)) + b for b in blobs)
a = np.frombuffer(raw + bytes(-len(raw) % 32), np.uint8).reshape(-1, 32); q = a.copy(); q[1:] -= a[:-1]; open(out + '/cast.bin', 'wb').write(struct.pack('<II', a.size, 32) + zlib.compress(q.T.tobytes(), 9))      # packRead() in render.cpp
print(len(blobs), 'people', len(pics), 'pictures %.1f MB' % ((os.path.getsize(out + '/cast.bin') + sum(os.path.getsize(out + '/cast/' + q) for q in os.listdir(out + '/cast'))) / 1e6))
