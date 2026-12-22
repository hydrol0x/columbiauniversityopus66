import sys,io,os,concurrent.futures as cf
from msget import grab,IDX
from PIL import Image
os.makedirs('mat',exist_ok=True)
def one(a):
    n,c=a;p=f'mat/{n}.{c}.png' if c!='basecolor' else f'mat/{n}.basecolor.jpg'
    if os.path.exists(p): return None
    try:
        im=Image.open(io.BytesIO(grab(n,c)));im.load()
        im=im.convert('L' if c in('roughness','displacement','metallic') else 'RGB').resize((2048,2048),Image.LANCZOS)
        im.save(p,quality=94);return None
    except Exception as e: return f'{n}.{c} ERR {e!r}'[:120]
J=[(n,c) for n in open('mats.txt').read().split() for c in('basecolor','normal','roughness','displacement') if n in IDX]
miss=[n for n in open('mats.txt').read().split() if n not in IDX];print('missing',miss,flush=True)
with cf.ThreadPoolExecutor(4) as ex:
    for i,r in enumerate(ex.map(one,J)):
        if r: print(r,flush=True)
print('done',len(J),flush=True)
