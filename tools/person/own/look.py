#!/usr/bin/env python3
# Writes web/ownhead/look_shaders.js, the programs of the door's renderer (web/ownhead/look.js) out of the engine's own files in shaders/, and web/ownhead/look_tables.js: how the eight bodies stand (the pose of web/bodies). Run again after either changes.
import json, os, re, struct, sys, zlib
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'); SH = ROOT + '/shaders/'; sys.path.insert(0, ROOT + '/tools/person')
es = re.search(r'#define GLSL_ES "(.*?)"\n', open(ROOT + '/src/gl.h').read())[1].encode().decode('unicode_escape') + '#define LIFTED\n#define TIER 2\n#define SMN 1024.\n'
def src(f, d=0): return '\n'.join(src(m[1], d + 1) if (m := re.match(r'#include "([^"]+)"', l)) and d < 4 else l for l in open(SH + f).read().split('\n'))
EYES = re.findall(r'\{R"~\((.*?)\)~",\s*R"~\((.*?)\)~"\}', open(ROOT + '/src/owneyes.h').read(), re.S)
def eyes(f, t):
    for a, b in EYES if f == 'face.frag' else []: t = t.replace(a, b)
    return t
def bare(t): t = re.sub(r'/\*.*?\*/', ' ', t, flags=re.S); t = re.sub(r'//[^\n]*', '', t); t = re.sub(r'[ \t]+', ' ', t); return re.sub(r'\n\s*\n+', '\n', t)
def function(f, start):      # one function out of a file, whole
    t = open(SH + f).read(); a = t.index(start); e = t.index('{', a); d = 0
    while True:
        d += (t[e] == '{') - (t[e] == '}'); e += 1
        if not d: return t[a:e]
light = src('doorlight.glsl') + '\n' + function('light.frag', 'vec3 brdf(vec3 N') + '\n' + function('light.frag', 'float contact(vec3 P') + '\n'
P = dict(face=('face.vert', 'face.frag', '', ''), faceShade=('face.vert', 'face.frag', '#define SHADOW\n', ''), strand=('strand.vert', 'strand.frag', '', ''), strandShade=('strand.vert', 'strand.frag', '#define SHADOW\n', ''), body=('doorbody.vert', 'doorbody.frag', '', ''), bodyShade=('doorbody.vert', 'doorbody.frag', '#define SHADOW\n', ''),
         shade=('fs.vert', 'doorshade.frag', '', ''), plain=('fs.vert', 'doorplain.frag', '', light), skin=('fs.vert', 'skinlight.glsl', '#define SKIN\n', light), across=('fs.vert', 'ownscatter.frag', '#define FIRST\n', ''), down=('fs.vert', 'ownscatter.frag', '', ''), lens=('strand.vert', 'doorlens.frag', '', light.replace('in vec2 vUV;', '')), show=('fs.vert', 'doorshow.frag', '', ''))
frame = bare(src('frame.glsl')); texts = {}; out = []
for n, (v, f, d, extra) in P.items(): texts[n] = [d + 'FRAME_' + bare(src(v)), d + 'FRAME_' + bare(extra + eyes(f, src(f)))]
js = '// Made by tools/person/own/look.py out of shaders/: do not edit here\nconst HEAD = ' + json.dumps(es) + ', FRAME = ' + json.dumps(frame) + ';\nconst T = ' + json.dumps(texts, separators=(',\n', ':')) + ";\nexport const PROGRAMS = Object.fromEntries(Object.entries(T).map(([k, t]) => [k, t.map(s => { const at = s.indexOf('FRAME_'); return HEAD + s.slice(0, at) + FRAME + '\\n' + s.slice(at + 6); })]));\n"
os.makedirs(ROOT + '/web/ownhead', exist_ok=True); open(ROOT + '/web/ownhead/look_shaders.js', 'w').write(js)
# the pose of web_bodies.py: the first moment of standing, the head upright
from bodies import ROOT as PEOPLE, everybody
def clip(name):
    b = open(PEOPLE + '/clips.bin', 'rb').read(); n, bones = struct.unpack_from('<HH', b, 4); o = 8
    for _ in range(n):
        l = b[o]; c = b[o + 1:o + 1 + l].decode(); o += 2 + l; k, = struct.unpack_from('<H', b, o); o += 18; hip = np.frombuffer(b, '<f4', 3 * k, o).reshape(-1, 3); o += 12 * k; q = np.frombuffer(b, '<i2', k * bones * 4, o).reshape(k, bones, 4); o += k * bones * 8
        if c == name: return hip[0].astype(float), q[0].astype(float) / np.linalg.norm(q[0].astype(float), axis=1, keepdims=True)
def turn(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
E = everybody(); hip, Q = clip('idle'); J0 = E[0][0]; USED = [3, 4, 5, 6, 7, 18, 19, 38, 39]; T_ = []; HEAD, NECK = 5, 4      # the bones that side A's heads and our hair hang on
for J, up, _, _ in E:
    leg = J[30][2] / J0[30][2]; R = np.zeros((44, 3, 3)); T = np.zeros((44, 3))
    for k in range(44):
        q = turn(Q[k]) if k not in (NECK, HEAD) else np.eye(3)
        if up[k] < 0: R[k] = q; T[k] = J[k]; T[k][2] = hip[2] * leg if hip[2] > .5 else (J0[k][2] + hip[2]) * leg
        else: R[k] = R[up[k]] @ q; T[k] = T[up[k]] + R[up[k]] @ (J[k] - J[up[k]])
        if k == HEAD: R[k] = np.eye(3)
    A = T - np.einsum('kij,kj->ki', R, J); low = R[NECK] @ (J[NECK] - [0, 0, .105]) + A[NECK]; T_.append(dict(head=J[5].round(5).tolist(), go=(J - J0)[USED].round(5).tolist(), m=np.concatenate([R, A[..., None]], 2)[USED].round(5).reshape(len(USED), 12).tolist(), cut=round(float(low[2]), 4)))
open(ROOT + '/web/ownhead/look_tables.js', 'w').write('// Made by tools/person/own/look.py: for each of the eight bodies how far the bones BONES lie from where the walker has them (go), their matrices as the body stands in web/bodies (m, three rows of four), and from what height on the skin of the neck is that of the head (cut); head: the joint of the head\nexport const BONES = %s;\nexport const STAND = %s;\n' % (json.dumps(USED), json.dumps(T_, separators=(',', ':')))); print(len(js), 'bytes of programs')
