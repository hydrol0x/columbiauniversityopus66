#!/usr/bin/env python3
"""The maker of heads on this machine: the same C++ as in the page, MediaPipe's own Python for what looks at the picture, the lab's renderer to see it.
usage: own.py LIB.so sheet OUT.jpg PICTURE...      a row for each picture: the photograph, from the picture's own camera, straight, 40 degrees, from the side, from behind
LAB: /work/face/lab (tools/person/own/README.md). The larger net (GLR, web/ownhead/points.js) looks as well if web/vision has it (tools/fetch_vision.sh; GLR=... another file) and Python has ai_edge_litert; OWNPOINTS=0: without it, the shape from MediaPipe's points"""
import ctypes as C, gzip, os, sys, time, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../person/own/lab'))
import see
from gl import *
sys.path.append(L + 'A/tools/person'); L_ = None
def lib(path=None):
    global L_
    if L_: return L_
    L_ = C.CDLL(path or os.environ.get('OWN', '/work/own.so')); L_.own_get.restype = C.c_void_p; L_.own_get.argtypes = [C.c_char_p, C.c_int, C.c_int]; A = os.path.join(HERE, '../../assets/ownhead/'); m = gzip.open(os.environ.get('MODEL', A + 'model.bin')).read(); r = lambda n, f: np.ascontiguousarray(cv2.imread(A + n, f)); s, p, f = r('skin.jpg', 1)[..., ::-1].copy(), r('pore.jpg', 0), r('fold.jpg', 1)[..., ::-1].copy(); q = lambda a: a.ctypes.data_as(C.c_void_p)
    assert L_.own_load(m, len(m), q(s), q(p), q(f)) == 1; L_.own_begin.argtypes = [C.c_int, C.c_void_p] + [C.c_double] * 4; return L_
def get(name, dtype='u1', part=0, rng=0):
    p = L_.own_get(name.encode(), part, rng); n = L_.own_size(); return np.frombuffer(C.string_at(p, n), dtype).copy() if p and n else np.zeros(0, dtype)
def frame(a, big=1280):
    """as in web/ownhead/worker.js: the head with hair and shoulders, square; parts outside of the photograph stay grey"""
    k = min(1, 1024 / max(a.shape)); q = see.points(cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else a)
    if q is None: return None
    p = q[0][:468, :2] / k; c = (p.min(0) + p.max(0)) / 2; r = (p.max(0) - p.min(0)).max() * 1.35; x0, y0 = c - [r, r * 1.08]; n = 2 * r; s = min(1.6, big / n) if n < big else big / n; N = int(round(n * s)); M = np.array([[s, 0, -x0 * s], [0, s, -y0 * s]]); b = cv2.GaussianBlur(a, (0, 0), .45 / s) if s < .75 else a
    im = cv2.warpAffine(b, M, (N, N), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return im, (-x0 * s, -y0 * s, (a.shape[1] - x0) * s, (a.shape[0] - y0) * s)
class Own: pass
LOOKS = [(0, 0, 0), (1.70, 0, 0), (1.95, .03, 0), (2.25, -.03, 0), (1.80, 0, .16), (2.05, 0, -.16), (1.55, .02, .08), (2.5, 0, -.08), (2.1, -.05, .25)]
def sure(im):
    """the points that several looks at the face agree on, as sure() in make.js"""
    N = len(im); got = []; b = None
    for v, (k, d, turn) in enumerate(LOOKS):
        if k: lo, hi = got[0][:468, :2].min(0), got[0][:468, :2].max(0); s = int(round((hi - lo).max() * k)); x, y = (lo + hi) / 2 - s / 2 + [d * s, 0]; co, si = np.cos(turn), np.sin(turn); R = np.array([[co, -si], [si, co]]); M = np.c_[R, s / 2 - R @ [x + s / 2, y + s / 2]]; q = see.points(cv2.warpAffine(im, M, (s, s), flags=cv2.INTER_LINEAR))
        else: q = see.points(im)
        if q is not None: p = q[0].copy(); p[:, :2] = (p[:, :2] - M[:, 2]) @ R if k else p[:, :2]; got.append(p)
        if not got: return None
        if v < 3: continue
        w = np.ptp(got[0][:468, 0]); A = np.array([[np.linalg.norm((p - q)[:468, :2], axis=1).mean() / w < .017 for q in got] for p in got]); i = A.sum(1).argmax(); n = A[i].sum()
        if n >= 3 and n * 2 > len(got): return np.mean([q for q, a in zip(got, A[i]) if a], 0)
    return None
_glr = None
def larger(im, p, box):
    """the 729 points of GLR and how far off each may be, pixels of the framed picture: as look() in web/ownhead/points.js, the cuts as in Google's own code. None: it is not here"""
    global _glr
    if _glr is None:
        f = os.environ.get('GLR', os.path.join(HERE, '../../web/vision/glr_small_half.tflite'))
        try: from ai_edge_litert.interpreter import Interpreter; _glr = Interpreter(f, num_threads=int(os.environ.get('NT', '2'))); _glr.allocate_tensors()
        except (ImportError, ValueError) as e: print('the shape comes from MediaPipe\'s points: GLR is not here,', str(e)[:120], file=sys.stderr); _glr = False
    if not _glr: return None
    a = im.copy(); y, x = np.mgrid[:len(a), :len(a)] + .5; a[(x < box[0]) | (x > box[2]) | (y < box[1]) | (y > box[3])] = 0; square = lambda q: (lambda lo, hi: ((lo + hi) / 2 - (hi - lo).max() * .6 - .5, (hi - lo).max() * 1.2))(q.min(0), q.max(0)); o, s = square(p[:, :2]); was = None
    for k in range(3):
        z = 448 / s; q = min(1., 2 * z); b = cv2.resize(a, None, fx=q, fy=q, interpolation=cv2.INTER_AREA) if q < 1 else a; _glr.set_tensor(_glr.get_input_details()[0]['index'], cv2.warpAffine(b, np.array([[z / q, 0, -o[0] * z], [0, z / q, -o[1] * z]]), (448, 448), flags=cv2.INTER_LINEAR)[None]); _glr.invoke(); r = {v.size: v.ravel().astype(float) for v in (_glr.get_tensor(d['index']) for d in _glr.get_output_details())}; P = np.c_[r[1458].reshape(-1, 2) / z + o + .5, np.sqrt(r[729]) / z]; lo, hi = P[:, :2].min(0), P[:, :2].max(0)
        if was is not None: c = np.prod(np.maximum(0, np.minimum(hi, was[1]) - np.maximum(lo, was[0])))
        if was is not None and c / (np.prod(hi - lo) + np.prod(was[1] - was[0]) - c) > .95: break
        was = lo, hi; o, s = square(P[:, :2])
    return P
def look(a):
    """what the nets see: kept, for they are the slow part"""
    f = frame(a)
    if f is None: return None
    im, box = f; N = len(im); p = sure(im)
    if p is None: return None
    m1, h1 = see.masks(im); lo, hi = p[:468, :2].min(0), p[:468, :2].max(0); r = (hi - lo).max() * .85; c = (lo + hi) / 2 - [0, .12 * r]; x0, y0 = np.maximum(0, (c - r).astype(int)); x1, y1 = np.minimum(N, (c + r).astype(int)); m2, h2 = see.masks(im[y0:y1, x0:x1]); sm = lambda q: (np.dstack([cv2.resize(q[..., j], (256, 256), interpolation=cv2.INTER_AREA) for j in range(q.shape[2])]) if q.ndim > 2 else cv2.resize(q, (256, 256), interpolation=cv2.INTER_AREA)).astype('f4') if len(q) > 256 else q.astype('f4'); return dict(im=im, box=box, p=p, m=[sm(m1), sm(h1), sm(m2), sm(h2)], cut=(x0, y0, x1, y1), finer=larger(im, p, box))
def make(k, smile=-1, steps=8, log=False):
    l = lib(); im = k['im']; N = len(im); rgba = np.dstack([im, np.full((N, N), 255, np.uint8)]); q = lambda a: a.ctypes.data_as(C.c_void_p); l.own_begin(N, q(rgba), *k['box']); p = np.ascontiguousarray(k['p'], 'f8'); l.own_points(q(p)); m = [np.ascontiguousarray(x) for x in (k['m'][0], k['m'][-2])]; T = []; t = time.time(); l.own_masks(*sum([[q(x), x.shape[1], x.shape[0]] for x in m], []), *[int(v) for v in k['cut']]); T.append(time.time() - t); l.own_smile(int(smile)); f = k.get('finer') if os.environ.get('OWNPOINTS') != '0' else None; f is not None and l.own_finer(q(np.ascontiguousarray(f, 'f8')), len(f))
    for i in range(steps): t = time.time(); l.own_step(i); T.append(time.time() - t)
    o = Own(); o.im = im; o.box = k['box']; o.T = T; f = get('fit', 'f8'); names = 'dist f res sizeId sizeEx open nodded top0 hairarea crownhair crowncloth crownskin cut hang mou expo gap whites w0 w1 w2 gz00 gz01 gz10 gz11 sure smile tied fell match larger'.split(); o.fit = dict(zip(names, f)); o.what = get('what').tobytes().decode(); o.cam = get('cam', 'f8'); o.look = get('look', 'f8').reshape(-1, 3); o.move = get('move', 'i2').reshape(-1, 3); S = 1024; o.colr = get('colr'); o.fold = get('fold')
    if len(o.colr): o.colr = o.colr.reshape(S, S, 3); o.fold = o.fold.reshape(512, 512, 3)
    return o
def bin_of(o):
    """side A's face.bin with this person's places"""
    N = Bin(FA + 'face.bin'); v, t, solid, e = N.r[0]; v = v.copy(); v['p'] += o.move.astype('f4') * 5e-5; k = v['x'][:, 0]; import gnm as A_; key = np.round(N.r[0][0]['p'] * 1e6).astype(np.int64); u, inv = np.unique(np.c_[key, (k == 1) * 1], axis=0, return_inverse=True); inv = inv.ravel(); f = np.zeros((len(u), 3)); p = v['p'].astype(float); T = t[:solid]; fn = np.cross(p[T[:, 1]] - p[T[:, 0]], p[T[:, 2]] - p[T[:, 0]]); [np.add.at(f, inv[T[:, j]], fn) for j in range(3)]; nn = f[inv]; L2 = np.linalg.norm(nn, axis=1, keepdims=True); sol = np.isin(k, (0, 1, 4, 5)) & (L2[:, 0] > 0); nn = np.where(sol[:, None], nn / np.maximum(L2, 1e-15), un10(v['n'])); tt = un10(v['t']); tt = tt - nn * (tt * nn).sum(1, keepdims=True); tt /= np.maximum(np.linalg.norm(tt, axis=1, keepdims=True), 1e-9); v['n'] = A_.packn(nn); v['t'] = A_.packn(tt)
    b = Bin.__new__(Bin); b.names = N.names; b.look = o.look[:5].astype('f4').copy(); b.pivot = o.look[6:8].astype('f4'); b.r = [(v, t, solid, e)] * 3; return b
VT3 = '''#version 330
in vec3 p,n; in vec2 u; in vec3 c; in float k; uniform mat4 M; out vec3 P,N,K; out vec2 U; flat out float I; void main(){ P=p; N=n; U=u; K=c; I=k; gl_Position=M*vec4(p,1.); }'''
FT3 = '''#version 330
in vec3 P,N,K; in vec2 U; flat in float I; uniform int mode; uniform sampler2D C,SH; uniform vec4 lens; uniform vec3 eye,Ld,Lc,sky,ground,fill,Fd; uniform mat4 LM; uniform float cloth,metal; out vec4 o;
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
float shadow(vec3 p){ vec4 q=LM*vec4(p,1.); vec3 c=q.xyz*.5+.5; float s=0.; float a=ign(gl_FragCoord.yx)*6.283; for(int i=0;i<16;i++){ float r=sqrt((float(i)+.5)/16.)*.03,b=a+float(i)*2.39996; float z=texture(SH,c.xy+vec2(cos(b),sin(b))*r).r; s+=smoothstep(-.05,-.012,z-c.z); } return s/16.; }
void main(){ int k=int(I+.5); vec4 c=texture(C,U); float a=k==1?min(1.,c.a*1.4):k==2?1.:c.a; if((k==3)!=(mode==4)) discard; float cut=.12+.76*ign(gl_FragCoord.xy); if(k==3) a=1.; if(a<(mode==2?.5:cut)) discard; if(mode==2){ o=vec4(1); return; }
 vec3 n=normalize(N),v=normalize(eye-P); float in_=k<2&&dot(n,v)<-.12?.30:1.; if(dot(n,v)<0.) n=normalize(n-1.6*dot(n,v)*v); if(k==3){ float nv=max(dot(n,v),.02),F=.018+.98*pow(1.-nv,5.); vec3 hh=normalize(v+Ld); o=vec4(F*(mix(ground,sky,clamp(reflect(-v,n).z*.7+.5,0.,1.))+Lc*pow(max(dot(n,hh),0.),900.)*40.)+pow(lens.rgb,vec3(2.2))*lens.a*.02*sky,(1.-F)*exp(-lens.a*3.2/max(.35,nv))); return; } vec3 alb=pow(c.rgb,vec3(2.2))*K; float h=n.z*.5+.5; vec3 amb=mix(ground,sky,h)+fill*max(dot(n,Fd)*.6+.4,0.); float nl=k<2?clamp((dot(n,Ld)+.35)/1.35,0.,1.):max(dot(n,Ld),0.); vec3 r=alb*(amb+Lc*nl*mix(.45,1.,k<2?shadow(P+n*.004):1.))*in_; if(k<2) r+=(1.-cloth)*in_*.018*(Lc*pow(max(1.-abs(dot(normalize(cross(n,vec3(0,1,0))),normalize(v+Ld))),0.),12.))*.5; else { vec3 hh=normalize(v+Ld); r*=1.-.85*metal; r+=(mix(vec3(.04),alb,metal)+.4*pow(1.-max(dot(n,v),0.),5.))*(Lc*pow(max(dot(n,hh),0.),60.)*3.+mix(ground,sky,clamp(reflect(-v,n).z*.7+.5,0.,1.))*mix(.5,1.4,metal)); } o=vec4(r,1.); }'''
_p3 = None
class Thing:
    """HAIR, BEAR or GLAS as it goes into the file, drawn simply"""
    def __init__(s, part, rng=0):
        global _p3
        t = get('thing', 'f8', part); s.ok = len(t) > 0
        if not s.ok: return
        s.kind, s.flags = int(t[0]), int(t[1]); s.lens = t[2:6] / 255; s.metal = t[8] / 255 if len(t) > 8 else 0.; w, h = int(t[6]), int(t[7]); s.p = get('p', 'f4', part, rng).reshape(-1, 3); s.n = get('n', 'f4', part, rng).reshape(-1, 3); s.uv = get('uv', 'f4', part, rng).reshape(-1, 2); s.skull = get('skull', 'u2', part, rng); s.tint = get('tint', 'u1', part, rng).reshape(-1, 3); s.piece = get('piece', 'u1', part, rng); s.tri = get('tri', 'u4', part, rng).reshape(-1, 3); s.colour = get('colour', 'u1', part).reshape(h, w, 3); s.cover = get('cover', 'u1', part).reshape(h, w); s.tris = len(s.tri)
        if not len(s.tri): s.ok = False; return
        c = ctx()
        if _p3 is None: _p3 = c.program(vertex_shader=VT3, fragment_shader=FT3)
        d = np.concatenate([s.p, s.n, s.uv, s.tint / 128., s.piece[:, None]], 1).astype('f4'); s.vb = c.buffer(d.tobytes()); s.ib = c.buffer(s.tri.tobytes()); s.C = tex(np.dstack([s.colour, s.cover])); s.va = c.vertex_array(_p3, [(s.vb, '3f 3f 2f 3f 1f', 'p', 'n', 'u', 'c', 'k')], s.ib, skip_errors=True)
    def shadow(s, lm): s.C.use(8); [setu(_p3, k, v) for k, v in dict(LM=lm.T, M=lm.T, C=8, mode=2).items()]; s.va.render()
    def draw(s, M, eye, l, Ld, lm, tt):
        s.C.use(8); tt.use(5)
        for k, v in dict(M=M.T, LM=lm.T, eye=eye, Ld=Ld, Lc=np.array(l['Lc']), sky=np.array(l['sky']), ground=np.array(l['ground']), fill=np.array(l['fill']), Fd=np.array(l['Fd'], float) / np.linalg.norm(l['Fd']), C=8, SH=5, cloth=float(s.flags & 1), metal=float(s.metal), mode=0, lens=tuple(float(x) for x in s.lens)).items(): setu(_p3, k, v)
        s.va.render()
        if (s.piece == 3).any(): c = ctx(); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.SRC_ALPHA; setu(_p3, 'mode', 4); s.va.render(); c.disable(moderngl.BLEND)      # lenses: what they mirror is added, what they swallow stands in the alpha, as in shaders/ownlens.frag
    def free(s): [q.release() for q in (s.va, s.vb, s.ib, s.C)]
VIEWS = [(0, 4), (40, 4), (-90, 4), (180, 8)]
def draws(o, size=420, views=VIEWS, light='neutral', ss=2, own=True, rng=0, zoom=.95):
    """the picture, the same view of the head, and others"""
    h = Head(bin_of(o), o.colr[..., ::-1].copy(), cv2.resize(o.fold, (1024, 1024))[..., ::-1].copy()); X = [t for t in (Thing(k, rng) for k in range(3)) if t.ok]; o.tris = [t.tris for t in X]; N = len(o.im); V4 = o.cam[:16].reshape(4, 4); R = []
    if own: u = o.p2; c0 = (u.min(0) + u.max(0)) / 2; c0 = c0 - [0, .10 * (u.max(0) - u.min(0)).max()]; r = (u.max(0) - u.min(0)).max() * zoom; k = N / (2 * r); Z = np.eye(4); Z[0, 0] = Z[1, 1] = k; Z[0, 3] = -(c0[0] / N * 2 - 1) * k; Z[1, 3] = -(1 - c0[1] / N * 2) * k; M_ = np.array([[size / (2 * r), 0, (r - c0[0]) * size / (2 * r)], [0, size / (2 * r), (r - c0[1]) * size / (2 * r)]]); R += [cv2.warpAffine(o.im, M_, (size, size), flags=cv2.INTER_AREA, borderValue=(190, 196, 201)), b8(srgb(draw(h, Z @ V4, o.cam[16:], (size, size), light=light, extra=X, ss=ss)[..., :3]))]
    for y, pi in views: R.append(b8(srgb(draw(h, *view(y, pi, 1.0, 22.5, at=(0, 0, 1.605)), (size, size), light=light, extra=X, ss=ss)[..., :3])))
    h.free(); [t.free() for t in X]; return R
KEEP = os.environ.get('OWNKEEP', '/work/kept/')
def one(path, **k):
    import pickle; os.makedirs(KEEP, exist_ok=True); f = KEEP + os.path.basename(path) + '.pkl'
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(path): q = pickle.load(open(f, 'rb'))
    else: q = look(cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)); pickle.dump(q, open(f, 'wb'))
    if q is None: return None
    o = make(q, **k); o.p2 = q['p'][:468, :2]; o.name = os.path.basename(path)[:-4]; return o
if __name__ == '__main__':
    lib(sys.argv[1]); R = []
    for f in sys.argv[4:]:
        o = one(f)
        if o is None: print(f, 'no face'); continue
        print(o.name, o.what, 'shape from', 'GLR' if o.fit['larger'] else 'MediaPipe', 'seconds', np.round(o.T, 2).tolist(), 'dist %.2f id %.2f ex %.2f' % (o.fit['dist'], o.fit['sizeId'], o.fit['sizeEx'])); R.append(np.hstack(draws(o)))
    cv2.imwrite(sys.argv[3], np.vstack(R)[..., ::-1], [1, 90])
