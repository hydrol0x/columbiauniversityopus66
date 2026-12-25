#!/usr/bin/env python3
"""web/faces.json: where the 478 points that MediaPipe finds in a photograph of a face lie on the heads of the engine. Each head is drawn from the front as a camera sees it, the same finder looks at that picture,
and what it found is cast back onto the mesh: so its habits are the same on both sides and fall out. Needs numpy, Pillow, mediapipe and the two files named below.
usage: landmarks.py face_landmarker.task canonical_face_model.obj [DIRECTORY for pictures to look at]"""
import json, os, sys, numpy as np
from bodies import *
from PIL import Image
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
task, obj, look = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None; N = 1024; FAR = 1.1; WIN = (.29, .18, .64)      # WIN: FACE_U, FACE_V, FACE_S of src/person.h
canon = np.array([list(map(float, l.split()[1:4])) for l in open(obj) if l.startswith('v ')]); TRI = np.array([[int(q.split('/')[0]) - 1 for q in l.split()[1:4]] for l in open(obj) if l.startswith('f ')])
d = np.linalg.norm(canon[:, None] * [-1, 1, 1] - canon[None], axis=2); MIRROR = np.concatenate([d.argmin(1), np.arange(473, 478), np.arange(468, 473)]); assert (MIRROR[MIRROR] == np.arange(478)).all()
UPPER, UNDER = [191, 80, 81, 82, 13, 312, 311, 310, 415], [95, 88, 178, 87, 14, 317, 402, 318, 324]      # the inner edges of the lips, from one corner to the other
find = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=task), num_faces=1))
def seen(p, f):      # places of the body -> pixels and depth (near is large); the camera stands before the face, x of the body points at it
    k = f / (FAR - p[:, 0]); return np.stack([N / 2 + p[:, 1] * k, N / 2 - (p[:, 2] - MID) * k], 1), p[:, 0]
out = dict(window=WIN, tri=TRI.ravel().tolist(), lips=[UPPER, UNDER], mirror=MIRROR.tolist(), bodies=[])
for b, (J, up, P, pics) in enumerate(everybody()):
    head, tri = P['head']['r'][0]; p = head['p'].astype(float); uv = head['uv'] / 65535.; MID = J[-6][2] - .025; f = N * FAR / .30; col = np.full((N, N, 3), .55); zb = None; first = None
    for part in ('head', 'eyes', 'brows', 'brows_lash'):
        c, t = P[part]['r'][0]; q = c['p'].astype(float); xy, z = seen(q, f); idx, bar, Z = draw(xy, z + (.0004 if part.startswith('brows') else 0), t, (N, N), None if zb is None else zb.copy()); m = idx >= 0; T = t[idx[m]]; w = bar[m]; u = np.einsum('nk,nkj->nj', w, c['uv'][T] / 65535.); n = np.einsum('nk,nkj->nj', w, normals(c)[T]); pic = linear(picture(pics[P[part]['layer']])); a = picture(pics[P[part]['layer']], 'h'); S = pic.shape[0]; i = np.clip((u * S).astype(int), 0, S - 1); s = .35 + .65 * np.clip(n @ np.array([.86, .22, .46]), 0, 1); tone = pic[i[:, 1], i[:, 0]] * s[:, None] * (1.6 if part in ('head', 'eyes') else 1); al = a[i[:, 1], i[:, 0]][:, None] if part.startswith('brows') else 1
        if part == 'head': first = (idx, bar, Z)
        k = np.nonzero(m); col[k] = col[k] * (1 - al) + tone * al; zb = Z if part in ('head', 'eyes') else zb
    im = (srgb(col) * 255).astype(np.uint8); r = find.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(im))); assert r.face_landmarks, b; L = np.array([[q.x * N, q.y * N, q.z * N] for q in r.face_landmarks[0]])
    # back onto the head: the nearest pixel in which skin is seen that belongs to the outside of the head (not the hollow of the eye behind the lids)
    idx, bar, Z = first; eyes = zb > Z + 1e-6; ok = (idx >= 0) & ~eyes; T = tri[np.maximum(idx, 0)]; UV = np.einsum('hwk,hwkj->hwj', bar, uv[T]); PO = np.einsum('hwk,hwkj->hwj', bar, p[T]); NO = np.einsum('hwk,hwkj->hwj', bar, normals(head)[T]); lid = np.hypot(PO[..., 1] - J[-6][1], PO[..., 2] - J[-6][2]) < .012; lid |= np.hypot(PO[..., 1] - J[-5][1], PO[..., 2] - J[-5][2]) < .012; ok &= ~(lid & (PO[..., 0] < J[-6][0] - .001)); ok &= (NO[..., 0] > .02); ok &= ~((np.abs(PO[..., 1]) < .032) & (np.abs(PO[..., 2] - J[-6][2] + .070) < .028) & (PO[..., 0] < J[-6][0] + .010))      # nor what is seen of the inside between lips that do not quite close
    yy, xx = np.nonzero(ok); place = np.stack([xx + .5, yy + .5], 1)
    def cast(q):
        g = ((place - q[:2]) ** 2).sum(1); k = np.argsort(g)[:9]; k = k[g[k] <= g[k[0]] + 2.5]; return UV[yy[k], xx[k]].mean(0), np.sqrt(g[k[0]])
    got = [cast(q) for q in L[:468]]; U = np.array([g[0] for g in got]); M = MIRROR[:468]; print(b, NAMES[b], 'farthest from the skin %.1f px' % max(g[1] for g in got), 'left against right %.4f of the picture' % np.abs(U[:, 1] + U[M][:, 1] - 1).mean())
    # where the lips meet: the finder puts the inner edges of closed lips a little beside it, but those of an open mouth right on it
    seam = []
    for up_, low in zip(UPPER, UNDER):
        x = int(round((L[up_, 0] + L[low, 0]) / 2)); y0, y1 = int(L[up_, 1]) - 30, int(L[low, 1]) + 30; c = np.nonzero(ok[y0:y1, x])[0] + y0; u = UV[c, x, 0]; j = int(np.argmax(np.diff(u))); seam.append((UV[c[j], x], UV[c[j + 1], x]))
    seam = np.array(seam); flip = seam[::-1] * [1, -1] + [0, 1]; seam = (seam + flip) / 2; print('   lips open by', np.round((seam[:, 1, 0] - seam[:, 0, 0]), 3))
    U = (U + np.stack([U[M][:, 0], 1 - U[M][:, 1]], 1)) / 2; D = (L - [N / 2, N / 2, 0]) * [1, -1, -1]; D = (D + D[MIRROR] * [-1, 1, 1]) / 2 / f * FAR      # the finder's own points: metres, x to the right of the picture (the body's left), y up, z towards the camera
    out['bodies'].append(dict(uv=np.round((U - WIN[:2]) / WIN[2], 4).ravel().tolist(), found=np.round(D * 1000, 2).ravel().tolist(), seam=np.round((seam - WIN[:2]) / WIN[2], 4).ravel().tolist()))
    if look:
        for q in L: x, y = int(q[0]), int(q[1]); im[max(y - 1, 0):y + 2, max(x - 1, 0):x + 2] = (0, 255, 0)
        g = (picture(pics[0], size=N) * 255).astype(np.uint8)
        for a in TRI:
            for s, e in ((0, 1), (1, 2), (2, 0)):
                for k in np.linspace(0, 1, 60): x, y = ((U[a[s]] * (1 - k) + U[a[e]] * k) * N).astype(int); g[min(y, N - 1), min(x, N - 1)] = (0, 255, 0)
        Image.fromarray(np.concatenate([im, g], 1)).save('%s/landmarks%d.png' % (look, b))
json.dump(out, open(os.path.join(ROOT, '..', '..', 'web', 'faces.json'), 'w'), separators=(',', ':')); print(os.path.getsize(os.path.join(ROOT, '..', '..', 'web', 'faces.json')), 'bytes')
