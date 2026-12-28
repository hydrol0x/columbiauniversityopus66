# Takes crumbs out of the relief pictures of clothes: python3 tools/person/crumbs.py NAME... (assets/person/cast/NAME_n.jpg, _h.jpg)
# A crumb is a small spot where the normal leans much further than all around it: left where cloth lay in folds upon itself while the picture was made.
# Seams and hems lean less than that and stay.
import sys, os, struct, zlib, cv2, numpy as np
D = os.path.join(os.path.dirname(__file__), '../../assets/person/cast/'); LEAN = float(os.environ.get('LEAN', 24)); RIBS = os.environ.get('RIBS')      # RIBS=1 for knitted cuffs
def write(path, a):      # a new file, not into the old one: trees may share it
    ok, d = cv2.imencode('.jpg', a, [cv2.IMWRITE_JPEG_QUALITY, 95]); assert ok; open(path + '.new', 'wb').write(d.tobytes()); os.replace(path + '.new', path)
def cloth():      # assets/person/cast.bin: the parts of every body, by the picture they wear
    D = open(os.path.join(os.path.dirname(__file__), '../../assets/person/cast.bin'), 'rb').read(); n, st = struct.unpack('<II', D[:8]); d = np.cumsum(np.frombuffer(zlib.decompress(D[8:]), np.uint8).reshape(st, n // st), axis=1, dtype=np.uint8).T.reshape(-1).tobytes()
    corner = np.dtype([('p', '<f4', 3), ('n', '<u4'), ('uv', '<u2', 2), ('b', 'u1', 4), ('w', 'u1', 4), ('x', 'u1', 4)]); people, pics = struct.unpack_from('<HH', d, 4); p = 8; names = []; out = {}
    for _ in range(pics): names.append(d[p + 1:p + 1 + d[p]].decode()); p += 1 + d[p]
    for k in range(people):
        l, = struct.unpack_from('<I', d, p); q = p + 4; p = q + l; parts, bones = struct.unpack_from('<HH', d, q + 4); q += 8 + bones * 14
        for _ in range(parts):
            q += 1 + d[q]; layer, kind, rough = d[q:q + 3]; q += 3; R = struct.unpack_from('<%dI' % (2 * rough), d, q); q += 8 * rough
            for r in range(rough):
                v = np.frombuffer(d, corner, R[2 * r], q); q += 32 * R[2 * r]; i = np.frombuffer(d, '<u4', R[2 * r + 1], q); q += 4 * R[2 * r + 1]
                if not r and layer < len(names): out.setdefault(os.path.basename(names[layer]), []).append(v['uv'][i.reshape(-1, 3)] / 65535.)
    return out
PARTS = cloth()
def cut(name, N):
    m = np.zeros((N, N), np.uint8)
    for part in PARTS.get(name, []) or PARTS.get(name[:-1] + '0', []):      # one cut, several prints
        for t in part: cv2.fillConvexPoly(m, (t * N).round().astype(np.int32), 255)
    return m
for name in sys.argv[1:]:
    n = cv2.imread(D + name + '_n.jpg'); k = n.shape[0] // 1024
    calm = cv2.medianBlur(n, 21 * k + (k % 2 == 0)); off = np.abs(n.astype(float) - calm).max(2)
    inside = cv2.erode(cut(name, n.shape[0]), np.ones((9 * k, 9 * k))) > 0      # the edge of a piece leans by nature
    some, mark, box, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(((off > LEAN) & inside).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3 * k, 3 * k))), connectivity=8); hot = np.zeros(mark.shape, np.uint8)
    for q in range(1, some):
        x, y, a, b, area = box[q]; long = np.hypot(a, b)
        if (long > 40 * k and area < long * 7 * k) or (RIBS and long > 9 * k and area < long * 2.6 * k): continue      # a seam or a hem; the ribs of a cuff
        hot[y:y + b, x:x + a] |= (mark[y:y + b, x:x + a] == q).astype(np.uint8)
    hot = cv2.dilate(hot, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9 * k, 9 * k)))
    w = cv2.GaussianBlur(hot.astype(np.float32), (0, 0), 1.6 * k)[..., None]; w = np.clip(w * 1.6, 0, 1)
    for part in ('_n', '_h'):
        if not os.path.exists(D + name + part + '.jpg'): continue
        a = cv2.imread(D + name + part + '.jpg', cv2.IMREAD_UNCHANGED); a = a if a.ndim == 3 else a[..., None]
        c = cv2.GaussianBlur(cv2.medianBlur(a, 21 * k + (k % 2 == 0)), (0, 0), 3 * k); c = c if c.ndim == 3 else c[..., None]
        o = np.clip(a * (1 - w) + c * w, 0, 255).round().astype(np.uint8)
        if part == '_n':      # and the rim of every piece, where the normals of the bent edge stand like teeth, gets the cloth beside it
            well = cv2.erode(cut(name, a.shape[0]), np.ones((7 * k, 7 * k))) > 0; _, near = cv2.distanceTransformWithLabels((~well).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); at = np.zeros(near.max() + 1, np.int64); at[near[well]] = np.flatnonzero(well); far = cv2.distanceTransform((~well).astype(np.uint8), cv2.DIST_L2, 5)
            soft = cv2.GaussianBlur(o, (0, 0), 1.2 * k).reshape(-1, 3); o = np.where(((~well) & (far < 24 * k))[..., None], soft[at[near]], o)
        if not os.environ.get('TRY'): write(D + name + part + '.jpg', o)
        else: cv2.imwrite(os.path.join(os.environ['TRY'], name + part + '.png'), np.hstack([a, o]))
    print(name, n.shape[0], 'smoothed %.2f %%' % (100 * hot.mean()))
