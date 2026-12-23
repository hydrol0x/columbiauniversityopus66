import sys;sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/walls')
from ms import *
import concurrent.futures as cf
def one(n):
    p=f'walls/full/{n}.jpg'
    if os.path.exists(p): return n+' have'
    if n not in IDX: return n+' MISSING'
    t=time.time()
    try: im=get(n,'basecolor');im.convert('RGB').resize((1024,1024),Image.LANCZOS).save(p,quality=90);return f'{n} {im.size} {time.time()-t:.0f}s size={IDX[n]["metadata"].get("physical_size")}'
    except Exception as e: return f'{n} ERR {e!r}'[:150]
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(one,sys.argv[1:]): print(r,flush=True)
