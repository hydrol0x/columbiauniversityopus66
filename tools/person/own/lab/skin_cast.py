#!/usr/bin/env python3
# skin_cast.py IN.jpg OUT.jpg: the skin that all heads share (assets/ownhead/skin.jpg) without the bluish cast along the jaw and at the sides of the cheeks, the shade of shaven beards in the scans it was made of.
# Only the broad colour changes and only where it is colder than the cheeks and the neck: pores, brightness, ears, nose, lips and lids stay as they are
import sys, cv2, numpy as np
a = cv2.imread(sys.argv[1]).astype('f4') / 255; l = np.log(np.maximum(a, 0) ** 2.2 + .004); H, W = l.shape[:2]; k = W / 1024
c = np.dstack([l[..., 2] - l[..., 1], l[..., 0] - l[..., 1]])      # red and blue against green
warm = c[..., 0] - c[..., 1]; skip = np.zeros((H, W), 'f4')      # what has a colour of its own: lips, eyes and brows, nostrils, ears, the inside of the mouth
for x, y, w, h in ((512, 372, 95, 45), (398, 675, 62, 95), (626, 675, 62, 95), (512, 480, 80, 60), (145, 610, 62, 190), (879, 610, 62, 190), (980, 985, 70, 60)): cv2.ellipse(skip, (int(x * k), int(y * k)), (int(w * k), int(h * k)), 0, 0, 360, 1, -1)
use = 1 - skip; S = 14 * k; blur = lambda i: cv2.GaussianBlur(i, (0, 0), S); n = blur(use); low = np.dstack([blur(c[..., i] * use) / np.maximum(n, 1e-3) for i in (0, 1)]); face = np.zeros((H, W), bool); face[int(60 * k):int(900 * k), int(180 * k):int(844 * k)] = True
goal = np.array([np.quantile(low[..., i][face & (skip < .5)], q) for i, q in ((0, .86), (1, .14))]); d = goal - low; d[..., 0] = np.maximum(d[..., 0], 0); d[..., 1] = np.minimum(d[..., 1], 0)
keep = cv2.GaussianBlur(use, (0, 0), 6 * k)[..., None]; y, x = np.mgrid[0:H, 0:W] / k; at = lambda v, lo, hi, s: np.clip((v - lo) / s + .5, 0, 1) * np.clip((hi - v) / s + .5, 0, 1); keep = keep * (at(x, 150, 874, 90) * at(y, 20, 930, 70))[..., None]
d *= keep; g = -(d[..., 0] * .2126 + d[..., 1] * .0722); o = l + np.dstack([d[..., 1] + g, g, d[..., 0] + g]); cv2.imwrite(sys.argv[2], np.clip(np.maximum(np.exp(o) - .004, 0) ** (1 / 2.2) * 255 + .5, 0, 255).astype('u1'), [cv2.IMWRITE_JPEG_QUALITY, 92])
