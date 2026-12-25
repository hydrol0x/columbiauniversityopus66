"""Quick looks at a bird without the engine: sun, sky, the pictures of paint.py. For the person who works on the shapes, not for the game."""
import ctypes, os, subprocess, tempfile, numpy as np
_d = os.path.dirname(os.path.abspath(__file__)); _so = os.path.join(tempfile.gettempdir(), "birds_raster.so")
if not os.path.exists(_so) or os.path.getmtime(_so) < os.path.getmtime(_d + "/raster.c"): subprocess.check_call(["gcc", "-O3", "-march=native", "-shared", "-fPIC", _d + "/raster.c", "-lm", "-o", _so])
_l = ctypes.CDLL(_so); P = lambda a: a.ctypes.data_as(ctypes.c_void_p)
def raster(f, p4, uv, cut, mask, W, H):
    f = np.ascontiguousarray(f, np.int32); p4 = np.ascontiguousarray(p4, np.float32); uv = np.ascontiguousarray(uv, np.float32); i = np.empty((H, W), np.int32); b = np.empty((H, W, 3), np.float32); z = np.empty((H, W), np.float32)
    c = None if cut is None else np.ascontiguousarray(cut, np.uint8); m = None if mask is None else np.ascontiguousarray(mask, np.uint8)
    _l.raster(len(f), P(f), P(p4), P(uv), P(c) if c is not None else None, 0 if m is None else m.shape[0], P(m) if m is not None else None, W, H, P(i), P(b), P(z)); return i, b, z
def picture(m, tex=None, view=(0, 5), at=None, wide=300., W=900, H=700, ss=2, sun=(.5, .55, .7), bg=(.62, .64, .66), far=None):
    """view: turned round (0: from its left side, 90 from the front), looked down on, in degrees; wide: millimetres across; far: metres to the eye, None: no perspective. tex: dict c (linear 0..1), n (normal map), mask, rough"""
    a, e = np.radians(view[0]), np.radians(view[1]); d = -np.array([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)]); r = np.cross(d, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, d); p = m["p"]; at = (p.min(0) + p.max(0)) / 2 if at is None else np.asarray(at, float); q = p - at; W2, H2 = W * ss, H * ss; s = W2 / wide
    dep = q @ d; w = np.ones(len(p)) if far is None else far * 1000 / (far * 1000 + dep); sun = r * -sun[0] - d * sun[1] + np.array([0, 0, 1.]) * sun[2]; p4 = np.stack([W2 / 2 + (q @ r) * s * w, H2 / 2 - (q @ u) * s * w, dep, w], 1); cut = np.isin(m["k"][m["f"][:, 0], 0], (1, 4))
    i, b, z = raster(m["f"], p4, m["uv"], cut if tex else None, tex["mask"] if tex else None, W2, H2); hit = i >= 0; f = m["f"][i[hit]]; bb = b[hit][:, :, None]; g = lambda x: (x[f] * bb).sum(1); N = g(m["n"]); N /= np.linalg.norm(N, axis=1, keepdims=True); back = (N @ d) > 0; pos = g(m["p"])
    col = np.full((len(f), 3), .35); rough = np.full(len(f), .7); uv = g(m["uv"])
    if tex:
        S = tex["c"].shape[0]; x, y = np.clip(uv[:, 0] * S, 0, S - 1).astype(int), np.clip(uv[:, 1] * S, 0, S - 1).astype(int); col = tex["c"][y, x].copy(); rough = tex["rough"][y, x]
        e1, e2 = m["p"][f[:, 1]] - m["p"][f[:, 0]], m["p"][f[:, 2]] - m["p"][f[:, 0]]; t1, t2 = m["uv"][f[:, 1]] - m["uv"][f[:, 0]], m["uv"][f[:, 2]] - m["uv"][f[:, 0]]; D = t1[:, 0] * t2[:, 1] - t2[:, 0] * t1[:, 1]; D = np.where(np.abs(D) < 1e-12, 1e-12, D)[:, None]; T = (e1 * t2[:, 1:2] - e2 * t1[:, 1:2]) / D; Bt = (e2 * t1[:, 0:1] - e1 * t2[:, 0:1]) / D
        un = lambda v: v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9); T = un(T - N * (T * N).sum(1, keepdims=True)); Bt = un(Bt - N * (Bt * N).sum(1, keepdims=True)); n = tex["n"][y, x]; N = un(np.where(back[:, None], -N, N) * np.sqrt(np.maximum(.05, 1 - n[:, 0:1] ** 2 - n[:, 1:2] ** 2)) + T * n[:, 0:1] + Bt * n[:, 1:2])
        under = tex.get("under"); 
        if under is not None: k = (m["k"][m["f"][i[hit]][:, 0], 0] == 1) & back; col[k] = col[k] * (1 - under[3]) + np.asarray(under[:3]) * under[3]
        if "irid" in tex: col = tex["irid"](col, tex["gloss"][y, x], N, -d, pos, np.asarray(sun) / np.linalg.norm(sun))
    else: N = np.where(back[:, None], -N, N)
    L = np.asarray(sun, float) / np.linalg.norm(sun); Lw = L; ao = g(m["k"])[:, 1]; nl = np.clip(N @ Lw, 0, 1); hem = .5 + .5 * N[:, 2]; hv = Lw - d; hv = hv / np.linalg.norm(hv); nh = np.clip(N @ hv, 0, 1); al = rough ** 2; sp = al ** 2 / (np.pi * ((nh ** 2) * (al ** 2 - 1) + 1) ** 2) * .04 * .25; bnc = .35 * (1 - hem)
    # shadow of the bird on itself
    l1 = np.cross(Lw, [0, 0, 1]); l1 /= np.linalg.norm(l1); l2 = np.cross(l1, Lw); ext = np.linalg.norm(p - at, axis=1).max() * 1.05; SM = 1400; sp4 = np.stack([(q @ l1 / ext * .5 + .5) * SM, (q @ l2 / ext * .5 + .5) * SM, -(q @ Lw), np.ones(len(p))], 1); _, _, sz = raster(m["f"], sp4, m["uv"], cut if tex else None, tex["mask"] if tex else None, SM, SM); pq = pos - at + N * 1.0; sh = 0.
    for ox, oy in ((-1, -1), (1, -1), (-1, 1), (1, 1), (0, 0)): X = np.clip((pq @ l1 / ext * .5 + .5) * SM + ox * 1.5, 0, SM - 1).astype(int); Y = np.clip((pq @ l2 / ext * .5 + .5) * SM + oy * 1.5, 0, SM - 1).astype(int); sh = sh + (sz[Y, X] > -(pq @ Lw) - .8) / 5
    lit = col * ((nl * sh * 2.6 / 1.0)[:, None] * [1, .97, .9] + (hem * ao * .75)[:, None] * [.85, .95, 1.1] + (bnc * ao)[:, None]) + (sp * nl * sh * 9 + .02 * hem * ao)[:, None]
    out = np.empty((H2, W2, 3)); out[:] = np.asarray(bg) ** 2.2; out[hit] = lit; out = out.reshape(H, ss, W, ss, 3).mean((1, 3)); return (np.clip(1 - np.exp(-out * .95), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
