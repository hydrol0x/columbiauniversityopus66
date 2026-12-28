#!/usr/bin/env python3
"""Is skin on the campus as light and of the hue that the file says? One bald head in plain greys and in skins of known value, or any heads, seen from 1.1 m under cloud, in the sun and with the sun behind; cheeks and forehead of the
picture against the file's own picture of the skin at the same corners. Nothing of it belongs into the repository.
    card.py make BALD.head FOLDER        FOLDER/g18.head ... and FOLDER/views.txt; then  build/morningside --city -2 --shots FOLDER/views.txt FOLDER/out --size 600 600 --frames 8   (LOSSLESS=1)
    card.py make BALD.head FOLDER A.head B.head ...      these heads instead of the cards
    card.py say FOLDER                   shown / file, linear light: brightness of cheek and forehead, red against blue, brightest channel of the cheek. Hair over a cheek spoils its number: look at the pictures"""
import io, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); import headfile as H
SKINS = dict(g04=(.04,) * 3, g18=(.18,) * 3, g36=(.36,) * 3, g60=(.60,) * 3, vdark=(.095, .047, .032), dark=(.195, .105, .068), brown=(.342, .212, .141), fair=(.68, .42, .31))
VIEWS = (('cloud', 'overcast', -90, -98.1, 90), ('sun', 'clear', -90, -98.1, 90), ('back', 'clear', 90, -95.9, -90)); W = np.array([.2126, .7152, .0722])
light = lambda f: (lambda c: np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4))(np.asarray(Image.open(f).convert('RGB')).astype(float) / 255)
def make(bald, to, *heads):
    os.makedirs(to, exist_ok=True); b = open(bald, 'rb').read(); names = {}
    for n, c in ({} if heads else SKINS).items():
        q = H.parts(b); s = H.srgb(np.array(c)); q['COLR'] = H.jpeg(np.zeros((1024, 1024, 3), np.uint8) + s, 95); t = bytearray(q['TONE']); t[0:3] = t[15:18] = bytes(s); q['TONE'] = bytes(t); names[n] = os.path.abspath(f'{to}/{n}.head'); H.write(names[n], b[5], q)
    for f in heads: names[os.path.basename(f)[:-5]] = os.path.abspath(f)
    with open(to + '/views.txt', 'w') as o:
        for n, f in names.items():
            for tag, sky, yaw, y, see in VIEWS: o.write(f'person off\nperson 0 -97 {yaw} idle .2 summer\nown {f} \n{n}@{tag} {sky} 0 {y} 1.60 {see} 0 33.4\n')
def say(to):
    m = H.mean(HERE + '/../../../../assets/ownhead/shared/face.bin'); v = m['r'][0]['v']; p, uv, z, x = v['p'], v['uv'] / 65535., m['pivot'][:, 2].mean(), m['pivot'][0, 0]; skin = (v['x'][:, 0] == 0) & (p[:, 0] > x - .01)
    cheek = skin & (np.abs(np.abs(p[:, 1]) - .036) < .010) & (np.abs(p[:, 2] - z + .036) < .009); brow = skin & (np.abs(p[:, 1]) < .018) & (np.abs(p[:, 2] - z - .042) < .009); files = {}
    for l in open(to + '/views.txt'):
        if l.startswith('own '): f = l.split()[1]
        elif '@' in l: files[l.split()[0]] = f
    for name, f in files.items():
        g = f'{to}/out/{name}.png'; g = g if os.path.exists(g) else g[:-3] + 'jpg'
        if not os.path.exists(g): continue
        c = light(io.BytesIO(H.parts(open(f, 'rb').read())['COLR'])); s = len(c); at = lambda k: np.median(c[(uv[k][:, 1] * s).astype(int).clip(0, s - 1), (uv[k][:, 0] * s).astype(int).clip(0, s - 1)], 0); a = light(g); k = len(a) / 600; q = lambda x, y: np.median(a[int((y - 8) * k):int((y + 9) * k), int((x - 8) * k):int((x + 9) * k)].reshape(-1, 3), 0)
        l, r, top, C, B = q(262, 275), q(320, 270), q(280, 195), at(cheek), at(brow); o = (l + r) / 2; print(f'{name:28s} cheek {o @ W / (C @ W):.2f}  forehead {top @ W / (B @ W):.2f}  red/blue {o[0] / o[2] / (C[0] / C[2]):.2f}  brightest channel {H.srgb(max(l.max(), r.max()))} of 255')
if __name__ == '__main__': make(*sys.argv[2:]) if sys.argv[1] == 'make' else say(sys.argv[2])
