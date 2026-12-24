#!/usr/bin/env python3
"""Pictures for the signs -> assets/type/art0.png .. (sheets of 2048 x 2048, first row at the FOOT of the picture), art.txt (name, sheet, x0 y0 x1 y1 in texels) and map.txt (what is lettered on the map).
The one drawing so far is `campus`, the plan on the map stands: our own, made from the survey in assets/world (streets, pavements, lawns, walks, stairs, footprints). Only flat areas and lines are
in the picture; numbers, names and legend are set as print over it by src/area_signs.cpp, so they stay sharp. Colours follow the stands on Low Plaza (walk of July 2018, 300 s).
map.txt: B number x y group name | S x y turn cap name | W x y (wheelchair) | N x y name; x y run from 0 to 1 over the picture, y upwards. Run: python3 tools/cook_signart.py (15 s)"""
import os, json, struct, math
import numpy as np, cv2
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); W = A + '/world/'
N = 2048; X0, X1, Y0 = -424., 424., -475.; PW, PH = 2040, 1960; K = PW / (X1 - X0); Y1 = Y0 + PH / K; SS = 3
NAVY, BLOCK, CITY, UNI, SISTER, LAWN, PARK, PAVE, WALK, LINE, STEP, WATER = (66, 78, 112), (178, 186, 202), (150, 163, 186), (34, 42, 76), (84, 97, 132), (98, 150, 92), (86, 138, 86), (204, 208, 212), (216, 219, 216), (108, 122, 150), (146, 154, 170), (120, 150, 190)
def ground():
    d = open(W + 'ground.bin', 'rb').read(); p = 4; G = {}
    for _ in range(struct.unpack_from('<i', d, 0)[0]):
        L = d[p]; nm = d[p + 1:p + 1 + L].decode(); p += 1 + L; t = struct.unpack_from('<i', d, p)[0]; p += 4; G[nm] = np.frombuffer(d, '<f4', t * 9, p).reshape(-1, 3, 3)[:, :, :2]; p += t * 36
    return G
def buildings():
    d = open(W + 'buildings.bin', 'rb').read(); n = struct.unpack_from('<i', d, 0)[0]; p = 4; B = []
    for _ in range(n):
        b, yr, lv, z0, z1, cx, cy = struct.unpack_from('<iiiffff', d, p); p += 28; s = []
        for k in range(4): L = d[p]; s.append(d[p + 1:p + 1 + L].decode()); p += 1 + L
        m = struct.unpack_from('<i', d, p)[0]; p += 4; S = []
        for _ in range(m): t = d[p]; q = d[p + 1]; p += 2; S.append((chr(t), np.frombuffer(d, '<i2', q * 3, p).reshape(-1, 3)[:, :2] / 100 + [cx, cy])); p += q * 6
        B.append((b, z1 - z0, cx, cy, S))
    return B
im = np.zeros((PH * SS, PW * SS, 3), np.uint8); im[:] = BLOCK; SH = 4
def px(a): a = np.asarray(a, float).reshape(-1, 2); return np.round((a - [X0, Y0]) * K * SS * (1 << SH)).astype(np.int32)      # first row of the array: the foot
def tris(T, c):
    m = ((T[:, :, 0].max(1) > X0) & (T[:, :, 0].min(1) < X1) & (T[:, :, 1].max(1) > Y0) & (T[:, :, 1].min(1) < Y1)); T = T[m]
    if len(T): cv2.fillPoly(im, list(px(T).reshape(-1, 3, 2)), c, cv2.LINE_8, SH)
def line(P, w, c): cv2.polylines(im, [px(P)], False, c, max(1, round(w * K * SS)), cv2.LINE_AA, SH)
G = ground(); B = buildings(); F = json.load(open(W + 'features.json'))
for s in ('yard', 'sidewalk', 'median'): tris(G.get(s, np.zeros((0, 3, 2))), BLOCK)
tris(G['parkgrass'], PARK); tris(G['parkpath'], WALK); tris(G['road'], NAVY); tris(G['curb'], BLOCK); tris(G['median'], LAWN)
rp = json.load(open(W + 'riverside.json')); e = int((-336 - X0) * K * SS); w = im[:, :e]; w[(w == BLOCK).all(-1)] = PARK      # Riverside Park and its drive lie outside the ground of ground.bin
def rings(L, c):
    for q in L: cv2.fillPoly(im, [px(r) for r in q['rings']], c, cv2.LINE_8, SH)
rings([q for q in rp['missing'] if q['mat'] != 'road'], BLOCK); rings([q for q in rp['missing'] if q['mat'] == 'road'], NAVY); rings([q for q in rp['missing'] if q.get('top') == 'planted'], LAWN); rings(rp['paths'], WALK)
CAMP = ['brick', 'hex', 'granite', 'limestone', 'pinkgranite', 'concrete', 'pupinpav', 'bluestone', 'courtbrick', 'gravel'] + [k for k in G if k not in ('road', 'sidewalk', 'curb', 'lawn', 'ivy', 'mulch', 'yard', 'median', 'crosswalk', 'paint', 'parkgrass', 'parkpath', 'water', 'brick', 'hex', 'granite', 'limestone', 'pinkgranite', 'concrete', 'pupinpav', 'bluestone', 'courtbrick', 'gravel')]
for s in CAMP: tris(G[s], PAVE)
for s in ('lawn', 'ivy', 'mulch'): tris(G[s], LAWN)
if 'water' in G: tris(G['water'], WATER)
for s in F['stairs']:                                                                              # treads as fine lines
    x0, y0, x1, y1 = s['r']; cv2.fillPoly(im, [px([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])], PAVE, cv2.LINE_8, SH); d = s['d']
    n = max(2, int((y1 - y0 if d in 'NS' else x1 - x0) / 1.1))
    for k in range(n + 1): t = k / n; line([(x0, y0 + (y1 - y0) * t), (x1, y0 + (y1 - y0) * t)] if d in 'NS' else [(x0 + (x1 - x0) * t, y0), (x0 + (x1 - x0) * t, y1)], .25, STEP)
for t in F['trees']:                                                                               # crowns on the lawns and walks of the campus
    if -118 < t[0] < 118 and -270 < t[1] < 205: cv2.circle(im, tuple(int(v) for v in px([t[:2]])[0]), int(max(1.6, min(4., t[2] * .17)) * K * SS * 16), (80, 132, 80), -1, cv2.LINE_AA, SH)
# ---- the university's own buildings, their neighbours of the same family, the rest: groups 0 1 2 3 of the legend are campus, residence halls, affiliates, landmarks
OWN = {1084457: ('Dodge Hall', 0), 1084466: ('Earl Hall', 0), 1084465: ('Lewisohn Hall', 0), 1084467: ('Mathematics', 0), 1084468: ('Havemeyer Hall', 0), 1084469: ('Chandler Hall', 0), 1084473: ('Uris Hall', 0), 1084477: ('Northwest Corner Building', 0), 1084476: ('Schapiro Center (CEPSR)', 0), 1084474: ('Mudd Hall', 0), 1084475: ('Computer Science', 0),
    1089234: ('Fairchild Hall', 0), 1084461: ('Schermerhorn Hall', 0), 1084463: ('Schermerhorn Extension', 0), 1084460: ('Avery Hall', 0), 1084459: ('Fayerweather Hall', 0), 1084464: ('St. Paul’s Chapel', 0), 1084471: ('Buell Hall', 0), 1084458: ('Philosophy Hall', 0), 1082159: ('Kent Hall', 0), 1084472: ('Low Memorial Library', 0), 1082164: ('Pulitzer Hall (Journalism)', 0),
    1084846: ('Hamilton Hall', 0), 1082165: ('Butler Library', 0), 1082166: ('Alfred Lerner Hall', 0), 1076680: ('Jerome Greene Hall', 0), 1059497: ('International Affairs', 0), 1085710: ('Warren Hall', 0), 1059496: ('Casa Italiana', 0), 1083609: ('President’s House', 0), 1057383: ('Casa Hispanica', 0), 1059836: ('Knox Hall', 0),
    1082163: ('Furnald Hall', 1), 1084845: ('Hartley Hall', 1), 1082160: ('Wallach Hall', 1), 1083301: ('John Jay Hall', 1), 1082692: ('Carman Hall', 1), 1084328: ('Schapiro Hall', 1), 1057356: ('Revere Hall', 1), 1057357: ('River Hall', 1), 1057033: ('Ruggles Hall', 1), 1057049: ('Hogan Hall', 1), 1057018: ('Broadway Residence Hall', 1), 1057343: ('McVickar Hall', 1), 1056989: ('Armstrong Hall', 0),
    1059816: ('Milbank Hall', 2), 1079205: ('Altschul Hall', 2), 1082348: ('The Diana Center', 2), 1082350: ('Milstein Center', 2), 1082351: ('Barnard Hall', 2), 1082347: ('Sulzberger Hall', 2), 1082349: ('Hewitt Hall', 2), 1079204: ('Helen Reid Hall', 2), 1059646: ('Horace Mann', 2), 1088704: ('Zankel Hall', 2), 1088703: ('Russell Hall', 2), 1083644: ('Thompson Hall', 2), 1088705: ('Thorndike Hall', 2), 1088702: ('Macy Hall', 2), 1083643: ('Grace Dodge Hall', 2), 1059647: ('Whittier Hall', 2), 1059655: ('Bancroft Hall', 2),
    1081792: ('Riverside Church', 3), 1059835: ('Interchurch Center', 3), 1056039: ('Church of Notre Dame', 3), 1087387: ('Kraft Center', 3), 1057367: ('Broadway Presbyterian Church', 3), 1057331: ('Bank Street College', 3), 1081598: ('St. Hilda’s & St. Hugh’s', 3)}
AT = [('Pupin Hall', 0, -62, 189), ('Wien Hall', 1, 240, -72), ('Faculty House', 0, 266, -45), ('East Campus', 1, 256, 25), ('Heyman Center', 0, 268, -8)]      # one survey number for two, or none
def outline(b): return [s[:, :] for t, s in b[4] if t in 'RG' and len(s) > 2]
shape = np.zeros(im.shape[:2], np.uint8)
for own in (0, 1):
    for b in B:
        if not (X0 - 60 < b[2] < X1 + 60 and Y0 - 60 < b[3] < Y1 + 60) or b[1] < 3.2: continue
        g = OWN.get(b[0]); uni = g is not None or b[0] in (1083610, 1059498) or (abs(b[2] + 62) < 3 and abs(b[3] - 189) < 3)
        if uni != bool(own) or (b[2] < -352 and not uni): continue
        P = [px(s) for s in outline(b)]; c = CITY if not uni or (g and g[1] == 3) else SISTER if g and g[1] == 2 else UNI
        m = shape * 0 if False else None
        for q in P: cv2.fillPoly(im, [q], c, cv2.LINE_8, SH)
        # the outer edge only: fill the footprint in a small mask and stroke its contour
        if P:
            a = np.vstack(P) >> SH; lo = a.min(0) - 6; hi = a.max(0) + 6; M = np.zeros((hi[1] - lo[1], hi[0] - lo[0]), np.uint8)
            for q in P: cv2.fillPoly(M, [q - (lo << SH)], 255, cv2.LINE_8, SH)
            M = cv2.morphologyEx(M, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); C, _ = cv2.findContours(M, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
            for q in C: q = q.reshape(-1, 2) + lo; cv2.polylines(im, [q.reshape(-1, 1, 2)], True, WALK if uni else LINE, 2 if not uni else 3, cv2.LINE_AA)
# the way without steps (dotted, light blue on white): College Walk from gate to gate, the two walks of the upper campus, the Revson bridge
for P in ([(-124, -104.7), (124, -104.7)], [(-32, -104.7), (-32, -89)], [(124, -30), (150, -30)]): line(P, 2.6, WALK); [cv2.circle(im, tuple(int(v) for v in px([(np.array(a) + (np.array(b) - a) * t)])[0]), int(.95 * K * SS * 16), (38, 104, 190), -1, cv2.LINE_AA, SH) for a, b in zip(P, P[1:]) for t in np.arange(0, 1.0001, 3.4 / max(3.4, math.dist(a, b)))]
q = cv2.resize(im, (PW, PH), interpolation=cv2.INTER_AREA); out = np.zeros((N, N, 3), np.uint8); out[:] = NAVY; out[:PH, :PW] = q; out[PH:, :PW] = q[-1:]; out[:, PW:] = out[:, PW - 1:PW]
cv2.imwrite(A + '/type/art0.png', out[:, :, ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 9]); open(A + '/type/art.txt', 'w').write(f'campus 0 2 2 {PW - 2} {PH - 2}\ncampus_gate 0 {round(PW * .200)} 2 {round(PW * .815)} {PH - 2}\n')      # the second: the part of it that hangs by the Broadway gate, see mapPanel
u = lambda x, y: (round((x - X0) / (X1 - X0), 4), round((y - Y0) / (Y1 - Y0), 4)); L = []; names = [(n, g, b[2], b[3]) for b in B for n, g in [OWN.get(b[0], (None, 0))] if n] + AT
MOVE = {'Uris Hall': (0, 100), 'Buell Hall': (59, -34), 'Computer Science': (99, 160), 'Knox Hall': (-194, 226), 'Milbank Hall': (-194, 190), 'Casa Hispanica': (-237, -128)}
for g in range(4):
    for n, _, x, y in sorted((q for q in names if q[1] == g), key=lambda q: q[0].lower()): L.append((g, n, *MOVE.get(n, (x, y))))
R = [f'B {k + 1} {u(x, y)[0]} {u(x, y)[1]} {g} {n}' for k, (g, n, x, y) in enumerate(L)]
for n, x, y, t in (('BROADWAY', -149, 60, 90), ('BROADWAY', -149, -330, 90), ('AMSTERDAM AVENUE', 133, 70, 90), ('AMSTERDAM AVENUE', 133, -330, 90), ('CLAREMONT AVENUE', -236, 60, 90), ('RIVERSIDE DRIVE', -333, 20, 90), ('MORNINGSIDE DRIVE', 297, -10, 90), ('WEST 120TH STREET', 0, 213, 0), ('WEST 114TH STREET', 10, -272, 0), ('WEST 113TH STREET', 10, -350.5, 0), ('WEST 112TH STREET', 10, -430, 0), ('WEST 116TH STREET', 214, -104.7, 0), ('WEST 116TH STREET', -200, -104.7, 0), ('COLLEGE WALK', 0, -104.7, 0), ('RIVERSIDE PARK', -388, -80, 90), ('MORNINGSIDE PARK', 372, -60, 90), ('WEST 115TH STREET', -200, -190, 0), ('WEST 118TH STREET', 214, 60, 0), ('WEST 119TH STREET', 214, 141, 0), ('WEST 122ND STREET', 0, 301, 0), ('SOUTH FIELD', 0, -180, 0), ('LOW PLAZA', 0, -72, 0)): R.append(f'S {u(x, y)[0]} {u(x, y)[1]} {t} 0 {n}')
for x, y in ((-122, -96), (122, -96), (100, 30), (-36, 119), (139, -30), (82, -66)): R.append(f'W {u(x, y)[0]} {u(x, y)[1]}')
R.append(f'M {u(-139, -104.7)[0]} {u(-139, -104.7)[1]} 116 St'); R.append(f'V {u(30, -42)[0]} {u(30, -42)[1]}'); R.append(f'X {u(-31, -42)[0]} {u(-31, -42)[1]}'); R.append(f'Z {u(-126, -104)[0]} {u(-126, -104)[1]}')
open(A + '/type/map.txt', 'w').write('\n'.join(R) + '\n'); print(len(L), 'numbered', os.path.getsize(A + '/type/art0.png') // 1024, 'KB')
