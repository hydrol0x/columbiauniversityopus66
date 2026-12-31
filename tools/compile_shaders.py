#!/usr/bin/env python3
"""Compiles the large shaders for real, without a window or the engine: a missing bracket or a line swallowed by a comment shows here in seconds, not as a black picture.
Needs glslangValidator (Debian: glslang-tools); does nothing without it. Silent and 0 if all is well."""
import os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); gl = shutil.which('glslangValidator')
if not gl: print('glslangValidator is not installed: shaders not compiled'); sys.exit(0)
h = open(R + '/src/world.h').read(); m = re.search(r'enum\s+Mat\b[^{]*\{(.*?)\};', h, re.S); num = {}; n = 0
for e in re.sub(r'//[^\n]*|/\*.*?\*/', '', m[1], flags=re.S).split(','):
    e = e.strip()
    if not e: continue
    a, _, b = e.partition('=')
    if b.strip(): n = int(b, 0) if re.fullmatch(r'\s*\w+\s*', b) and b.strip()[0].isdigit() else num.get(b.strip(), n)
    num[a.strip()] = n; n += 1
val = lambda x: num[x.strip()] if x.strip() in num else eval(re.sub(r'\b[ML]_\w+', lambda q: str(num.get(q[0], 0)), x), {})
ids = 'const int ' + ','.join('%s=%d' % (a, val(b)) for a, b in re.findall(r'^ID\((\w+),\s*([^)]+)\)', open(R + '/src/shader_ids.inc').read(), re.M)) + ';\n'
where = []
def source(f, d=0):
    o = ['#line 1 "%s"' % f]
    for i, l in enumerate(open(R + '/shaders/' + f).read().split('\n'), 1):
        q = re.match(r'#include "([^"]+)"', l)
        if q and d < 4: o += source(q[1], d + 1) + ['#line %d "%s"' % (i + 1, f)]
        else: o.append(l)
    return o
DIRECT = '--direct' in sys.argv; sys.argv = [a for a in sys.argv if a != '--direct']      # as a headset has them: every surface lights itself (direct.glsl), the way render.cpp's direct() puts them together
TIER = '0' if DIRECT else sys.argv[1] if len(sys.argv) > 1 else '2'      # the kind of device: src/quality.h
LOOKS = sys.argv[2:3] or ['1', '0']      # which of the two, both if none is named; 0: the picture as the program for the desktop draws it by itself (src/looks.h)
JOBS = [(f + e, d) for f, w in (('hairs', ('', '#define CARDS\n')), ('face', ('', '#define SHADOW\n', '#define SHADOW\n#define HAIR\n'))) for d in w for e in ('.vert', '.frag')] + [('soak.frag', ''), ('sole.frag', ''), ('washing.frag', ''), ('washed.frag', ''), ('gear.frag', ''), ('gbuffer.frag', '#define SURFACE\n#define KIND 0\n#define DMIN 0\n')] + [('gbuffer.frag', '#define SURFACE\n#define INST\n#define DMIN 0\n#define KIND %d\n' % k) for k in range(4)] + [('sprig.frag', '#define INST\n#define SPRIG\n#define KIND 2\n'), ('glass.frag', '#define KIND 0\n'), ('carglass.frag', '#define INST\n#define CARPANE\n#define KIND 3\n'), ('carshade.frag', '#define INST\n#define CARSHADE\n#define KIND 3\n'), ('gbuffer.vert', '#define INST\n#define CARSHADE\n#define KIND 3\n'), ('gbuffer.vert', '#define INST\n#define KIND 3\n'), ('mirror.frag', ''), ('light.frag', ''), ('light.frag', '#define PART 1\n'), ('light.frag', '#define FACE_LIGHT_OUT\n#define PART 2\n'), ('post.frag', ''), ('grass.frag', '#define SURFACE\n'), ('cover.frag', '#define SURFACE\n'), ('person.frag', '#define SURFACE\n'), ('water.frag', ''), ('clouds.frag', ''), ('print.frag', '#define SURFACE\n'), ('lying.frag', ''), ('lying.frag', '#define PRINTS\n')]
# the rooms: finishes are numbered on from F_BEFORE as in src/inside_mats.h (defs() in src/inside.cpp)
mats = open(R + '/src/inside_mats.h').read(); first = int(re.search(r'F_BEFORE\s*=\s*(\d+)', mats)[1]) + 1
rooms = ''.join('#define F_%s %d\n' % (x, first + i) for i, x in enumerate(re.findall(r'\bX\((\w+), [\d.]+f, [01]\)', mats)))
JOBS += [('inside.frag', '#define SURFACE\n' + rooms), ('inside.frag', '#define SURFACE\n#define THING\n' + rooms), ('clear.frag', ''), ('spot.vert', ''), ('spot.frag', ''), ('pane.frag', rooms), ('person_pane.frag', '#define SHADOW\n'), ('person_pane.frag', '#define SHADOW\n#define ONLYHEAD\n'), ('inside.vert', '#define MIRRORED\n#define THING\n' + rooms), ('goggles.frag', ''), ('goggles.frag', '#define HDR\n'), ('gleam.frag', ''), ('deep.frag', ''), ('inside.vert', '#define SURFACE\n#define DEEP\n' + rooms), ('inside.vert', '#define SURFACE\n#define DEEP\n#define THING\n' + rooms), ('inside.vert', '#define SURFACE\n' + rooms), ('inside.vert', '#define SURFACE\n#define THING\n' + rooms)]
OUT = ''.join('layout(location = %d) out vec4 o%d;' % (k, k) + ' ' * (k < 2) for k in range(3))
def direct(t, f):
    at = t.find(OUT)
    if at < 0: return None
    stain, over = f in ('stain.frag', 'carshade.frag'), f == 'print.frag'; call = 'lightOver();' if over else 'light_();'
    t = t.replace(OUT, 'layout(location = 0) out vec4 oAll; vec4 o0, o1, o2; void light_() { oAll = vec4(2. * o0.rgb * o0.rgb, 1.); }' if stain else '\n' + '\n'.join(source('direct.glsl')) + ('\nvoid lightOver() { oAll = vec4(litHere(vec4(o0.rgb, 1.), vec4(o1.xyz, 0.), vec4(o2.rgb, 1.)), o0.a); }' if over else '') + '\n#line 900\n')
    while True:
        at = t.find('void main()', at)
        if at < 0: return t
        b = e = t.index('{', at); d = 0
        while True:
            d += (t[e] == '{') - (t[e] == '}')
            if not d: break
            e += 1
        m = t[b:e].replace('return;', '{ ' + call + ' return; }') + ' ' + call + ' '; t = t[:b] + m + t[e:]; at = b + len(m)
def one(j):
    f, d, look = j; t = '#version 410 core\n#define WEB 0\n#extension GL_GOOGLE_cpp_style_line_directive : enable\n#define TIER ' + TIER + '\n#define SMN 2048.\n' + ''.join('#define LOOK_%s %s\n' % (q, look) for q in ('SHADE', 'EYE', 'PEOPLE')) + '#define FACE_AT vec3(.5, .5, .5)\n' + d + ids + '\n'.join(source('frame.glsl') + source(f)) + '\n'
    if DIRECT:
        t = t.replace('#define SMN', '#define STEADY\n#define SMN', 1)
        if f == 'skytree.frag' or '#define INST' in d: t = t.replace('#define SMN', '#define COVERS\n#define SMN', 1)
        if f.endswith('.frag') and 'SHADOW' not in d and f != 'unpack.frag': t = direct(t, f) or t
    with tempfile.NamedTemporaryFile('w', suffix=f[-5:], delete=False) as q: q.write(t)
    r = subprocess.run([gl, q.name], capture_output=True, text=True); os.unlink(q.name); return [l for l in r.stdout.split('\n') if l.startswith('ERROR')][:4], f, d.replace('#define ', '').replace('\n', ' ')
if DIRECT: JOBS = [j for j in JOBS if j[0].endswith('.frag') and OUT in '\n'.join(source(j[0]))] + [('heaven.frag', ''), ('gather.frag', '')] + [('gbuffer.frag', '#define SURFACE\n#define NOISEMAP\n#define INST\n#define DMIN 0\n#define KIND %d\n' % k) for k in range(4)] + [('gbuffer.frag', '#define SURFACE\n#define NOISEMAP\n#define DMIN %d\n#define KIND 0\n' % k) for k in (0, 45, 90)] + [(f, '#define SURFACE\n') for f in ('stain.frag', 'carshade.frag', 'print.frag', 'person.frag', 'grass.frag', 'cover.frag', 'bird.frag', 'skyline.frag', 'chapel.frag', 'core.frag', 'dog.frag', 'gear.frag', 'lying.frag', 'aloft.frag', 'soar.frag', 'water.frag')] + [('skytree.frag', '#define SURFACE\n#define TREES\n'), ('sprig.frag', '#define NOISEMAP\n#define INST\n#define SPRIG\n#define KIND 2\n')]
bad = 0
with ThreadPoolExecutor(3) as p:
    for e, f, d in p.map(one, [j + (l,) for l in LOOKS for j in JOBS if l == LOOKS[0] or any('LOOK_' in x for x in source(j[0]))]):
        for l in e: print(f, d, l); bad = 1
sys.exit(bad)
