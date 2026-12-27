#!/usr/bin/env python3
"""web/bodies: the people of the engine for the page's own small picture of a player (portrait() in web/avatar.js), standing still. Made from assets/person, not kept in git; tools/web_build.sh calls this.
<n>.bin: u32 length of a JSON text, that text, padding to 4, then corners of 16 bytes (3 i16 place in tenths of a millimetre, u16 0, 3 i8 normal, u8 shade, 2 u16 uv) and u16 indices of each part.
<picture>_c.webp: colour and alpha, <picture>_n.webp: normal (x, y) and roughness.  usage: web_bodies.py [OUTDIR]"""
import json, os, struct, sys, numpy as np
from bodies import *
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '..', '..', 'web', 'bodies'); os.makedirs(OUT, exist_ok=True)
LEAVE = ('phone', 'cup', 'umbrella', 'bike', 'case', 'towel', 'helmet'); FINE = ('head', 'eyes', 'brows', 'hair0', 'hair1', 'hair0top', 'hair1top', 'top_summer', 'jacket', 'legs', 'legswide')
def clip(name):      # its first moment: hips, 44 turns against the parent (x y z w)
    b = open(ROOT + '/clips.bin', 'rb').read(); n, bones = struct.unpack_from('<HH', b, 4); o = 8
    for _ in range(n):
        l = b[o]; c = b[o + 1:o + 1 + l].decode(); o += 1 + l + 1; k, = struct.unpack_from('<H', b, o); o += 2 + 16; hip = np.frombuffer(b, '<f4', 3 * k, o).reshape(-1, 3); o += 12 * k; q = np.frombuffer(b, '<i2', k * bones * 4, o).reshape(k, bones, 4); o += k * bones * 8
        if c == name: return hip[0].astype(float), q[0].astype(float) / np.linalg.norm(q[0].astype(float), axis=1, keepdims=True)
def turn(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
E = everybody(); hip, Q = clip('idle'); rest0 = E[0][0]; used = set(); HEAD, NECK = 5, 4
for b, (J, up, P, pics) in enumerate(E):
    leg = J[30][2] / rest0[30][2]; R = np.zeros((44, 3, 3)); T = np.zeros((44, 3))
    for k in range(44):
        q = turn(Q[k]) if k not in (NECK, HEAD) else np.eye(3)
        if up[k] < 0: R[k] = q; T[k] = J[k] + [0, 0, 0]; T[k][2] = hip[2] * leg if hip[2] > .5 else (rest0[k][2] + hip[2]) * leg
        else: R[k] = R[up[k]] @ q; T[k] = T[up[k]] + R[up[k]] @ (J[k] - J[up[k]])
        if k == HEAD: R[k] = np.eye(3)      # the head upright, looking ahead: the map of a face is made for the pose in which it was modelled
    A = T - np.einsum('kij,kj->ki', R, J); blob = b''; parts = []
    if 'jacket' in P: P = {**P, 'top_under': P['top_summer']}      # the shirt under an open jacket lies closer, its sleeves are drawn in to the shoulder: as person.vert does it
    for name, p in P.items():
        if name.startswith(LEAVE): continue
        d, t = p['r'][0 if name in FINE else min(1, len(p['r']) - 1)]; w = d['w'] / d['w'].sum(1, keepdims=True); v = d['p'].astype(float); n = normals(d);
        if name == 'top_under': k = np.clip(((((d['b'] > 6) & (d['b'] < 12)) | ((d['b'] > 18) & (d['b'] < 24))) * w).sum(1) * 4 - 1.4, 0, 1); k = (k * k * (3 - 2 * k))[:, None]; v = (v - n * .006) * (1 - k) + np.stack([np.full(len(v), -.03), np.sign(v[:, 1]) * .175, np.full(len(v), 1.36)], 1) * k
        M = np.einsum('nk,nkij->nij', w, R[d['b']]); at = np.einsum('nij,nj->ni', M, v) + np.einsum('nk,nkj->nj', w, A[d['b']]); n = np.einsum('nij,nj->ni', M, n); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        c = np.zeros(len(d), np.dtype([('p', '<4i2'), ('n', '4i1'), ('uv', '<2u2')])); c['p'][:, :3] = np.round(at * 1e4); c['n'][:, :3] = np.round(n * 127); c['n'][:, 3] = d['x'][:, 2].astype(np.uint8).view(np.int8); c['uv'] = gaze(b, d) if name == 'eyes' else d['uv']; i = t.astype('<u2').tobytes(); i += bytes(-len(i) % 4); assert len(d) < 65536
        pic = pics[p['layer']].replace('/', '_'); used.add(pics[p['layer']]); parts.append(dict(name=name, pic=pic, kind=int(p['kind']), tint=int(d['x'][0, 3]), v=len(d), i=int(t.size), at=len(blob))); blob += c.tobytes() + i
    head = json.dumps(dict(body=b, parts=parts, eyes=np.round(T[[-6, -5]], 4).tolist()), separators=(',', ':')).encode(); head += b' ' * (-len(head) % 4); open('%s/%d.bin' % (OUT, b), 'wb').write(struct.pack('<I', len(head)) + head + blob); print(b, NAMES[b], len(parts), 'parts', (len(blob) + len(head)) // 1024, 'KB')
    if b == 0 and len(sys.argv) > 2: print(T[HEAD], J[HEAD])
total = 0; used |= {f'cast/{f[:-6]}' for q in used if q in ('cast/boxy0', 'cast/crew0', 'cast/wide0') for f in os.listdir(ROOT + '/cast') if f.startswith(q[5:-1]) and f.endswith('_c.jpg')}      # one cut, several pictures of it (wear.py): cut() in web/portrait.js picks one
for q in sorted(used):
    f = OUT + '/' + q.replace('/', '_'); size = 512; c = Image.fromarray((picture(q) * 255).astype(np.uint8)); a = Image.fromarray((picture(q, 'h') * 255).astype(np.uint8)); n = Image.fromarray((picture(q, 'n') * 255).astype(np.uint8)); c.putalpha(a.resize(c.size)); c.resize((size, size), Image.BOX).save(f + '_c.webp', quality=82, alpha_quality=80, exact=True); n.resize((size, size), Image.BOX).save(f + '_n.webp', quality=80); total += os.path.getsize(f + '_c.webp') + os.path.getsize(f + '_n.webp')
print(len(used), 'pictures twice', total // 1024, 'KB')
