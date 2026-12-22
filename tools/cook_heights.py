#!/usr/bin/env python3
"""Displacement maps: use the scan's own height where it has one, otherwise integrate the cooked normal map
(Frankot-Chellappa in the Fourier domain, which keeps tiling exact). Writes NN_name_h.jpg, 1 = highest.
usage: cook_heights.py SCANDIR TEXDIR (the wall layers bring their own from cook_walls.py)"""
import sys, os, glob, re
import numpy as np, cv2, multiprocessing as mp
SCAN, OUT = sys.argv[1], sys.argv[2]
SRC = {}
for m in re.finditer(r'\(scan, \((\d+), "(\w+)", "(\w+)"', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cook_textures.py")).read()): SRC[int(m[1])] = m[3]
def blurw(x, s):
    F = np.fft.rfft2(x); fy = np.fft.fftfreq(x.shape[0])[:, None]; fx = np.fft.rfftfreq(x.shape[1])[None]; return np.fft.irfft2(F * np.exp(-2 * (np.pi * s) ** 2 * (fx * fx + fy * fy)), x.shape)
def integrate(n):
    p = -n[..., 0] / np.maximum(n[..., 2], .2); q = n[..., 1] / np.maximum(n[..., 2], .2)          # image rows run downwards, green is up
    fy = np.fft.fftfreq(p.shape[0])[:, None] * 2j * np.pi; fx = np.fft.rfftfreq(p.shape[1])[None] * 2j * np.pi
    P, Q = np.fft.rfft2(p - p.mean()), np.fft.rfft2(q - q.mean()); d = np.abs(fx) ** 2 + np.abs(fy) ** 2; d[0, 0] = 1
    H = (np.conj(fx) * P + np.conj(fy) * Q) / d; H[0, 0] = 0; return np.fft.irfft2(H, p.shape)
def one(f):
    i = int(os.path.basename(f)[:2])
    if i in (7, 8, 9, 10, 13, 14, 15, 16, 17, 18, 19, 24, 26): return f"{os.path.basename(f)[:-6]}:cook_ground"      # brings its own height
    im = cv2.imread(f)[..., ::-1].astype(np.float32) / 255; h = None; src = "normal"
    if i in SRC:
        c = [x for x in glob.glob(f"{SCAN}/{SRC[i]}*") if re.search("disp|height", x)]
        if c: h = cv2.imread(c[0], cv2.IMREAD_UNCHANGED).astype(np.float32); h = h if h.ndim == 2 else h.mean(-1); h = cv2.resize(h, im.shape[:2][::-1], interpolation=cv2.INTER_AREA); src = "scan"
    if h is None or h.std() < 1e-6:
        n = im * 2 - 1; n[..., 2] = np.sqrt(np.maximum(.05, 1 - n[..., 0] ** 2 - n[..., 1] ** 2)); h = integrate(n); src = "normal"
    h = h - blurw(h, im.shape[0] / (7 if i in (13, 14, 15, 21, 22) else 13)); lo, hi = np.percentile(h, (.7, 99.3)); h = np.clip((h - lo) / max(hi - lo, 1e-6), 0, 1)
    cv2.imwrite(f.replace("_n.jpg", "_h.jpg"), (h * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 86]); return f"{os.path.basename(f)[:-6]}:{src}"
if __name__ == "__main__":
    with mp.Pool(4) as p: print(*p.imap(one, [f for f in sorted(glob.glob(f"{OUT}/[0-9][0-9]_*_n.jpg")) if int(os.path.basename(f)[:2]) not in (0, 1, 2, 3, 4, 5, 6, 11, 12, 21, 22, 23, 25)]))
