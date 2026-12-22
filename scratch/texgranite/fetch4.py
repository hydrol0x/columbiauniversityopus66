import sys;sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/walls')
from ms import *
import concurrent.futures as cf, numpy as np
def one(a):
    n,c=a;p=f'texgranite/src/{n}.{c}.'+('png' if c=='displacement' else 'jpg')
    if os.path.exists(p): return None
    try:
        im=get(n,c);x=np.asarray(im)
        if c=='displacement':
            import cv2
            x=x.astype(np.float32);x=x if x.ndim==2 else x[...,0];lo,hi=np.percentile(x[::4,::4],(.05,99.95));x=cv2.resize(x,(2048,2048),interpolation=cv2.INTER_AREA);cv2.imwrite(p,((x-lo)/max(hi-lo,1e-6)*60000+2700).clip(0,65535).astype(np.uint16));return f'{n}.{c} {im.size} {im.mode} range {lo} {hi}'
        if x.dtype!=np.uint8: x=(x.astype(np.float32)/(65535 if x.max()>255 else 1)*255+.5).clip(0,255).astype(np.uint8) if x.dtype.kind in 'uif' else x
        im=Image.fromarray(x);im=im.convert('L' if c in('roughness','displacement') else 'RGB')
        im.save(p,quality=95,subsampling=0);return f'{n}.{c} {im.size}'
    except Exception as e: return f'{n}.{c} ERR {e!r}'[:150]
with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(one,[(n,c) for n in sys.argv[1:] for c in('basecolor','normal','roughness','displacement')]):
        if r: print(r,flush=True)
print('done')
