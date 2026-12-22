"""get.py MODE names... : MODE pv -> 640 px preview of basecolor; full -> 2048 maps incl. 16-bit displacement to groundmat/src"""
import sys,os,io,concurrent.futures as cf,time
S='/tmp/claude-0/s/948675706019/scratchpad/';os.chdir(S);sys.path.insert(0,S)
from msget import grab,IDX
from PIL import Image
import numpy as np,cv2
Image.MAX_IMAGE_PIXELS=None
def dec(b): return cv2.imdecode(np.frombuffer(b,np.uint8),cv2.IMREAD_UNCHANGED)
def one(a):
    n,c,m=a;p=f'groundmat/pv/{n}.jpg' if m=='pv' else f'groundmat/src/{n}.{c}.png'
    if os.path.exists(p): return ''
    t=time.time()
    for k in range(2):
        try:
            b=grab(n,c);im=dec(b)
            if im is None: raise ValueError('decode')
            if m=='pv': cv2.imwrite(p,cv2.resize(im[...,:3] if im.ndim==3 else im,(640,640),interpolation=cv2.INTER_AREA),[1,90])
            else:
                f=im.astype(np.float32); f=cv2.resize(f,(2048,2048),interpolation=cv2.INTER_AREA)
                if c in('roughness','displacement') and f.ndim==3: f=f[...,0]
                if f.ndim==3: f=f[...,:3]
                cv2.imwrite(p,np.clip(f+.5,0,65535 if im.dtype==np.uint16 else 255).astype(im.dtype),[16,5])
            return f'{n}.{c} {im.shape} {im.dtype} {im.min()} {im.max()} {len(b)/1e6:.0f}MB {time.time()-t:.0f}s'
        except Exception as e: err=repr(e)[:100]
    return f'{n}.{c} ERR {err} lic {IDX.get(n,{}).get("metadata",{}).get("license")}'
if __name__=='__main__':
    m=sys.argv[1];os.makedirs('groundmat/pv',exist_ok=True);J=[]
    for n in sys.argv[2:]:
        if n not in IDX: print('missing',n);continue
        if IDX[n]['metadata']['license']!='CC0': print('not cc0',n);continue
        J+=[(n,c,m) for c in(['basecolor'] if m=='pv' else ['basecolor','normal','roughness','displacement'])]
    with cf.ThreadPoolExecutor(4) as ex:
        for r in ex.map(one,J):
            if r: print(r,flush=True)
