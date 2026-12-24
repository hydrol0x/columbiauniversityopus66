"""Measures the light in the shade against paths traced through the same world, before the camera's curve.

  tools/light_rank.py OUT [light ...] [--views REGEX] [--spp 24]
Draws the views below, traces them (TRUTH=samples, truth() in src/bake.cpp) and compares places where both see the same surface. OUT_0.jpg ...: a row for every view:
traced | ours | how far off (blue: ours too dark, red: too bright, full colour at two stops). The table says, for ground and walls, how much light comes straight
from the sky and how much is thrown back, traced and ours: the one tells whether the open sky is right, the other whether the baked bounce is.
Blades, leaves, metal, glass and lamps are left out; with a clear sky so is everything the sun shines on. A light is a preset or a moment such as at:0701-1545:clear."""
import argparse, os, re, subprocess, tempfile
import cv2, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIEWS = '''cw -70 -106 1.65 0 0 60
portico 9 -29.5 52.0 178 2 65
porticoS 8 -44 1.65 135 5 65
butler 8 -188 1.7 -95 12 62
court 86.3 55 1.65 265 4 62
avcourt 40 20 1.65 60 0 60
revson 128 -40 1.65 85 -5 65
deck 134 -10 1.65 -95 2 65
bench 92 -29 1.3 25 -8 60
hedge 60 -150 1.0 20 -8 60
chapel 70 14 1.65 165 2 60
stair -124.3 -97 1.7 90 -18 65
broadway -150 -60 1.65 90 6 60
noco -60 150 1.65 180 -4 60
furnald -94 -150 1.65 270 3 65'''
W, H, LM = 640, 360, np.array([.2126, .7152, .0722])
def lum(e): return e @ LM
def names():
    s = open(R + '/src/world.h').read(); s = s[s.index('enum Mat : uint8_t {'):]; s = re.sub(r'//[^\n]*', '', s[s.index('{') + 1:s.index('}')])
    n = [q.split('=')[0].strip().replace('M_', '', 1) for q in s.split(',') if q.strip()]; return [q for q in n if q not in ('LAYERS', 'COUNT')]
def draw(shots, out, env):
    subprocess.run(['xvfb-run', '-a', R + '/build/morningside', '--tex', '1024', '--shots', shots, out, '--size', str(W), str(H), '--frames', '24'], env=dict(os.environ, LIGHTDEF='NOSPEC', MEASURE='2', **env), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, cwd=R)
def linear(f):
    L = np.fromfile(f, np.float32)[1:].reshape(H, W, 12)[::-1]; glow = L[..., 7:10]; glow = glow * (glow.sum(-1, keepdims=True) < 50)
    return np.maximum(L[..., :3] - glow, 0) / np.maximum(L[..., 3:6], .004), L[..., 3:6], glow
def compare(d, dark, n, clear, M_NAMES):
    ours, alb, glow = linear(f'{d}/{n}.lin'); back = lum(ours) - lum(linear(f'{dark}/{n}.lin')[0])
    T = np.frombuffer(open(f'{d}/{n}.truth', 'rb').read()[8:], np.float32).reshape(H, W, 9); m = open(f'{d}/{n}.msr', 'rb').read()
    fov = np.frombuffer(m[8:40], np.float32)[5]; M = np.frombuffer(m[40:40 + W * H * 4], np.uint8).reshape(H, W, 4); mat = M[..., 0].astype(int) - 1; Z = np.frombuffer(m[40 + W * H * 4:], np.float32).reshape(H, W)
    f = 1 / np.tan(np.radians(fov) / 2); x = (np.arange(W) + .5) / W * 2 - 1; y = 1 - (np.arange(H) + .5) / H * 2; ray = np.sqrt(1 + (x[None] * W / H / f) ** 2 + (y[:, None] / f) ** 2)
    ratio = lum(alb) / np.maximum(lum(T[..., 3:6]), 1e-4); leave = [M_NAMES.index(q) for q in ('LAWN', 'HEDGE', 'LEAFBED', 'IVY', 'PAINT', 'IRON', 'BRONZE', 'VERDIGRIS', 'ALU', 'SASH', 'GLASS', 'CURTAINWALL', 'GLOBE', 'LAMPGLOW', 'CARGLASS', 'CHROME')]
    ok = (T[..., 6] > 0) & (np.abs(Z * ray - T[..., 6]) < .02 * T[..., 6] + .06) & (alb.max(-1) > .03) & (lum(glow) < .02) & ~np.isin(mat, leave) & (ratio > .35) & (ratio < 2.6)      # else a leaf, a card, a picture
    if clear and ok.any(): lit = T[..., 7] > .03 * np.percentile(T[..., 8][ok], 90); ok &= cv2.dilate(lit.astype(np.uint8), np.ones((7, 7), np.uint8)) == 0
    if ok.sum() < 500: return None
    E = T[..., :3]; top = np.percentile(lum(E)[ok], 99) * 2 + 1e-6; s = 7; w = cv2.boxFilter(ok.astype(np.float32), -1, (s, s), normalize=False)
    mean = lambda e: np.stack([cv2.boxFilter(np.where(ok, np.minimum(e[..., k], top), 0).astype(np.float32), -1, (s, s), normalize=False) for k in range(3)], -1) / np.maximum(w, 1)[..., None]
    t, o = mean(E), mean(ours); g = ok & (w > s * s * .45); eps = np.percentile(lum(E)[ok], 90) * .004; off = np.log2((lum(o) + eps) / (lum(t) + eps)); up = M[..., 3] / 127.5 - 1; parts = []
    for name, k in (('ground', up > .95), ('walls', np.abs(up) < .1)):
        z = ok & k
        if z.sum() > 400: sky = T[..., 8][z].mean(); all_ = lum(E)[z].mean(); parts.append((name, sky, all_ - sky, (lum(ours) - back)[z].mean(), back[z].mean()))
    p = np.clip(off / 2, -1, 1)[..., None]; grey = np.array([.95] * 3); hot = np.where(p > 0, (1 - p) * grey + p * np.array([.05, .05, .85]), (1 + p) * grey - p * np.array([.85, .25, .05])); hot[~g] = .25
    k = np.percentile(lum(alb * E)[ok], 85) / .5; show = lambda q: (np.clip(q / k, 0, 1) ** (1 / 2.2) * 255)[..., ::-1]
    return np.hstack([show(alb * E), show(alb * ours), hot * 255]).astype(np.uint8).copy(), np.median(off[g]), np.abs(off[g]).mean(), parts
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('out'); a.add_argument('light', nargs='*'); a.add_argument('--views', default='.*'); a.add_argument('--spp', default='24'); a = a.parse_args()
    rows, tot, M_NAMES = [], [], names()
    with tempfile.TemporaryDirectory() as tmp:
        d, dark = tmp + '/a', tmp + '/b'; os.mkdir(d); os.mkdir(dark); shots = []
        for l in a.light or ['at:0701-1545:clear', 'at:0320-1655:clear', 'overcast']: shots += [(v.split()[0] + '-' + re.sub(r'^at:', '', l).replace(':', '-'), l, v.split(None, 1)[1]) for v in VIEWS.split('\n') if re.fullmatch(a.views, v.split()[0])]
        open(tmp + '/shots.txt', 'w').write('\n'.join(' '.join(s) for s in shots) + '\n'); draw(tmp + '/shots.txt', d, {'TRUTH': a.spp}); draw(tmp + '/shots.txt', dark, {'NOBACK': '1'})
        print('stops off (+ ours too bright)   median  mean size | traced: sky, thrown back | ours: sky, thrown back')
        for n, l, _ in shots:
            q = compare(d, dark, n, l.startswith('at:') and 'overcast' not in l, M_NAMES)
            if not q: print('%-28s nothing to compare' % n); continue
            im, med, size, parts = q; tot.append((med, size)); cv2.putText(im, '%s %+.2f |%.2f|' % (n, med, size), (6, 18), 0, .55, (0, 255, 255), 1, cv2.LINE_AA); rows.append(im); print('%-30s %+.2f   %.2f' % (n, med, size))
            for p in parts: print('    %-26s                | %6.2f %6.2f | %6.2f %6.2f' % p)
    if not rows: raise SystemExit('nothing to compare')
    print('ALL median %+.3f, mean size %.3f' % tuple(np.mean(tot, 0)))
    for i in range(0, len(rows), 6): cv2.imwrite('%s_%d.jpg' % (a.out, i // 6), np.vstack(rows[i:i + 6]), [1, 86])
if __name__ == '__main__': main()
