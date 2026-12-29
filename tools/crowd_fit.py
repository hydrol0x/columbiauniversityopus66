#!/usr/bin/env python3
"""What is mended on the heads of passers-by on their way into the browser (tools/web_bundle.py); the files of assets/person/face stay as they are.
   crowd_fit.py OUT [NAME...]      the mended files as the program itself reads them, for pictures with --shots"""
import io, os, struct, sys, zlib
import numpy as np

# How far the lids of somebody hang down who stares: a share of the blink
LIDS = {'hugo': .20}
# Whose hair hangs lower in front or behind than at the sides, so that cards alone end there in points on the shoulder: cut level
LEVEL = {'jiwon', 'nadia'}

def tone(c):  # linear light. The fairest skin throws back some .45 to .50 of the red light and not more: above .34 it comes in gently, or cheeks in full sun lie so high on the curve that nothing of their shape is left
    r = c[..., :1]; return c * np.where(r > .34, (.34 + .14 * (1 - np.exp(-(np.maximum(r, .34) - .34) / .14))) / np.maximum(r, 1e-6), 1)
def fairer(im):  # the same for a picture
    from PIL import Image
    a = np.asarray(im.convert('RGB'), np.float32) / 255; a = tone(np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)); a = np.where(a < .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055); return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
def smooth(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def flare(p):  # never farther out than 72 mm: from there on the cloth of the shoulders lies on it. The shoulder muscle that climbs from behind the collar bone up the back of the neck: without it one looks past the neck into wide collars, where it is dark
    turn = np.degrees(np.arctan2(np.abs(p[:, 1]), p[:, 0] + .013)); by = .016 * smooth(1.560, 1.505, p[:, 2]) * smooth(70, 105, turn) * smooth(180, 150, turn); wide = np.abs(p[:, 1]); p[:, 1] = np.sign(p[:, 1]) * np.maximum(wide, np.minimum(wide + by, .072)); return p
def top(n, t):  # what stands before the corners: the last fifteen numbers are colours, the skin first
    o = bytearray(t); o[-60:-48] = tone(np.frombuffer(t[-60:-48], '<f4')).astype('<f4').tobytes(); return bytes(o)
def corners(n, lod):  # of all ranges: [((corners, indexes, solid, shapes), corners, indexes, shapes)]
    out, fine = [], None; f = LIDS.get(n, 0)
    for (c, m, s, sh), v, i, t in lod:
        v = np.frombuffer(v, np.uint8).reshape(c, 36).copy(); p = v[:, :12].copy().view('<f4').astype(np.float64); was = p.copy()
        if f:
            if sh: S = np.frombuffer(t, '<i2').reshape(sh, c, 8).copy(); go = S[:2, :, :3].astype(np.float64).sum(0) * 2e-6
            else: go = np.zeros_like(p); fp, fg, fk = fine; at = np.nonzero((np.abs(p[:, 2] - 1.62) < .05) & (p[:, 0] > .02))[0]; go[at] = [fg[np.argmin(((fp - p[k]) ** 2).sum(1) + (fk != v[k, 32]) * 1)] for k in at]
            if fine is None: fine = was, go, v[:, 32].copy()
            p += go * f
            if sh: S[:2] = np.round(S[:2] * (1 - f)); t = S.tobytes()      # shut is shut as before
        skin = v[:, 32] == 0; p[skin] = flare(p[skin]); v[:, :12] = p.astype('<f4').copy().view(np.uint8).reshape(c, 12); out.append(((c, m, s, sh), v.tobytes(), i, t))
    return out

def hem(n, v):  # the corners of the hair of one range: only where it ends, neither its colour nor how it shines
    if n not in LEVEL or not len(v): return v
    v = np.frombuffer(v, np.uint8).reshape(-1, 36).copy(); p = v[:, :12].copy().view('<f4').astype(np.float64); uv = v[:, 20:24].copy().view('<u2'); t = np.degrees(np.arctan2(p[:, 1], p[:, 0] + .01)); end = (uv[:, 1] > 62000) & (p[:, 2] < 1.53)
    if end.sum() < 8: return v.tobytes()
    TOP, AT = 1.545, 1.498; at = np.arange(-180, 180, 15.); low = np.array([np.quantile(p[q, 2], .3) if (q := end & (np.abs((t - a + 180) % 360 - 180) < 20)).any() else AT for a in at]); mine = np.interp(t, at, low, period=360)
    under = p[:, 2] < TOP; share = np.minimum(1, (TOP - AT) / (TOP - np.minimum(mine, TOP - .01))); p[under, 2] = TOP - (TOP - p[under, 2]) * share[under]; p[:, 2] = np.where(under, np.maximum(p[:, 2], AT - .008 + .25 * (p[:, 2] - AT + .008)), p[:, 2])
    dense = under & (uv[:, 0] < .51 * 65535); uv[dense, 1] = np.minimum(uv[dense, 1], int(.90 * 65535))      # the drawn strands thin out over their last tenth: a cut hem does not
    v[:, :12] = p.astype('<f4').copy().view(np.uint8).reshape(-1, 12); v[:, 20:24] = uv.astype('<u2').copy().view(np.uint8).reshape(-1, 4); return v.tobytes()

if __name__ == '__main__':
    from PIL import Image
    F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets/person/face/'); O = sys.argv[1]; who = sys.argv[2:] or [f[:-9] for f in os.listdir(F) if f.endswith('_hair.bin')]
    for n in who:
        d = open(F + n + '.bin', 'rb').read(); size, st = struct.unpack('<II', d[:8]); r = np.cumsum(np.frombuffer(zlib.decompress(d[8:]), np.uint8).reshape(st, size // st), axis=1, dtype=np.uint8).T.reshape(-1).tobytes(); at = 36
        for _ in range(struct.unpack_from('<I', r, 32)[0]): at += 1 + r[at]
        at += 60; head, lod = r[:8] + top(n, r[8:at]), []
        for _ in range(3): c, m, s, sh = struct.unpack_from('<4I', r, at); a = at + 16; b = a + c * 36; e = b + m * 4; at = e + sh * c * 16; lod.append(((c, m, s, sh), r[a:b], r[b:e], r[e:at]))
        d = open(F + n + '_hair.bin', 'rb').read(); hs, hst = struct.unpack('<II', d[:8]); h = np.cumsum(np.frombuffer(zlib.decompress(d[8:]), np.uint8).reshape(hst, hs // hst), axis=1, dtype=np.uint8).T.reshape(-1).tobytes(); a = 36; o = h[:36]
        for _ in range(3): c, m, k = struct.unpack_from('<3I', h, a); b = a + 12 + c * 36; e = b + m * 4 + (k + 3 & ~3); o += h[a:a + 12] + hem(n, h[a + 12:b]) + h[b:e]; a = e
        o = np.frombuffer(o + h[a:], np.uint8).reshape(-1, hst).T; open(f'{O}/{n}_hair.bin', 'wb').write(struct.pack('<II', o.size, hst) + zlib.compress(np.diff(o, axis=1, prepend=np.uint8(0)).astype(np.uint8).tobytes(), 6))
        print(n, [q[0] for q in lod], len(r) - at); raw = head + b''.join(struct.pack('<4I', *q) + v + i + t for q, v, i, t in corners(n, lod)) + r[at:]; o = np.frombuffer(raw, np.uint8).reshape(-1, st).T
        open(f'{O}/{n}.bin', 'wb').write(struct.pack('<II', o.size, st) + zlib.compress(np.diff(o, axis=1, prepend=np.uint8(0)).astype(np.uint8).tobytes(), 6)); fairer(Image.open(F + n + '_c.jpg')).save(f'{O}/{n}_c.jpg', quality=95, subsampling=0)
