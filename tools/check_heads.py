"""Are the heads that a browser gets those that were made? Draws all eight bodies at rest in a cooked world, once with its own bodies and once with those of the files, and measures the difference round the mouth and the eyes. Before every release:
  xvfb-run -a python3 tools/check_heads.py build-web/cooked1 [build-web/cooked2 ...] [--out DIR] [--tiers 012]      a minute and a half for each; --tiers: the people of these tiers, made on the spot, in the first of the worlds
It fails where a head differs more than LIMIT. (On 28 December 2026 it was found that the thinning of tier 1 had drawn every mouth crooked, online since the first version.)"""
import os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LIMIT = 12.; HAIR = {2: 24., 3: 24.}      # mean difference of the worst twentieth of the pixels round mouth and eyes, of 255. Sound heads have up to 6, the crooked ones had 23 to 60. HAIR: bodies whose hair hangs into the face, and is thinned as well
args = sys.argv[1:]
def value(n, d):
    if n not in args: return d
    i = args.index(n); v = args[i + 1]; del args[i:i + 2]; return v
OUT = value('--out', tempfile.mkdtemp()); TIERS = value('--tiers', ''); os.makedirs(OUT, exist_ok=True)
rows = open(R + '/tests/life.txt').read().split('person off\n')[1:]; LIST = OUT + '/rest.txt'
open(LIST, 'w').write(''.join('person off\n' + '\n'.join(r.split('\n')[:2]) + f'\nn{b} overcast -14.00 -101.00 1.62 90 0 30\n' for b, r in enumerate(rows)))
def draw(world, tier, name, raw):
    d = f'{OUT}/{name}'; e = dict(os.environ, NOPICS='1', **({'RAWPEOPLE': '1'} if raw else {})); subprocess.run([R + '/build/morningside', '--tier', str(tier), '--cooked', world, '--tex', '512', '--size', '300', '360', '--frames', '12', '--shots', LIST, d], cwd=R, env=e, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True); return [Image.open(f'{d}/n{b}.jpg').convert('RGB') for b in range(8)]
def differ(a, b, box): d = np.abs(np.asarray(a.crop(box)).astype(float) - np.asarray(b.crop(box))).mean(2).ravel(); return np.sort(d)[-len(d) // 20:].mean()
EYES, MOUTH = (178, 170, 266, 200), (205, 226, 262, 254); jobs = []; worlds = [os.path.abspath(a) for a in args]
if TIERS:
    base = worlds[0]
    for t in TIERS:      # another tier's people in this world: all the rest of it is linked
        w = f'{OUT}/world{t}'; os.makedirs(w, exist_ok=True)
        for f in os.listdir(base):
            if f != 'people.blk' and not os.path.lexists(f'{w}/{f}'): os.symlink(os.path.realpath(f'{base}/{f}'), f'{w}/{f}')
        subprocess.run([R + '/build/morningside'], cwd=R, env=dict(os.environ, PEOPLEBLK=w + '/people.blk', PEOPLETIER=t), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); jobs.append((f'people of tier {t}', w, int(base.rstrip('/')[-1])))
else: jobs = [(w, w, int(w.rstrip('/')[-1])) for w in worlds]
bad = 0
for k, (what, world, tier) in enumerate(jobs):
    a, b = draw(world, tier, f'cooked{k}', False), draw(world, tier, f'files{k}', True); sheet = Image.new('RGB', (8 * 220, 2 * 270 + 20)); d = ImageDraw.Draw(sheet); print(what)
    for n in range(8):
        e, m = differ(a[n], b[n], EYES), differ(a[n], b[n], MOUTH); ok = e < HAIR.get(n, LIMIT) and m < (HAIR[3] if n == 3 else LIMIT); bad += not ok; print(f'   body {n}: eyes {e:5.1f}, mouth {m:5.1f}   {"ok" if ok else "FAIL"}'); d.text((220 * n + 4, 4), f'{n}: {e:.1f} / {m:.1f}', fill='white' if ok else 'red')
        for r, p in enumerate((a[n], b[n])): sheet.paste(p.crop((157, 130, 285, 287)).resize((220, 270), 3), (220 * n, 20 + 270 * r))
    sheet.save(f'{OUT}/heads{k}.png'); print(f'   above the cooked ones, below those of the files: {OUT}/heads{k}.png')
print('heads: ' + (f'{bad} differ' if bad else 'all as they were made')); sys.exit(bad > 0)
