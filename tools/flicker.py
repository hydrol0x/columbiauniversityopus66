#!/usr/bin/env python3
"""How much a headset's picture flickers: DIR holds still0..7_left.png (VRSTILL=1 VRFAKE=DIR, src/vr.cpp). The first four are of a head at rest: any difference is noise. In the others it turns by a third of a pixel at a time:
what is left after the shift is taken out are edges that crawl. Prints both in steps of 255, mean and the worst hundredth, for the middle of the picture."""
import sys, numpy as np
from PIL import Image
def load(d, k): a = np.asarray(Image.open('%s/still%d_left.png' % (d, k)).convert('RGB'), float).mean(2); h, w = a.shape; return a[h//5:h*4//5, w//5:w*4//5]
for d in sys.argv[1:]:
    a = [load(d, k) for k in range(8)]; rest = [np.abs(a[k + 1] - a[k]) for k in range(1, 3)]; turn = []
    for k in range(4, 7):      # the shift between two pictures by least squares, taken out to first order
        gx = np.gradient((a[k] + a[k + 1]) / 2, axis=1); m = np.abs(gx) < 12; s = (gx[m] * (a[k + 1] - a[k])[m]).sum() / (gx[m] ** 2).sum(); turn.append(np.abs(a[k + 1] - a[k] - s * gx))
    f = lambda q: '%.2f mean, %.1f worst hundredth' % (np.mean(q), np.percentile(q, 99)); print('%s: at rest %s; turning %s' % (d, f(rest), f(turn)))
