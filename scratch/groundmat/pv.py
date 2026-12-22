import sys,os,io,concurrent.futures as cf
S='/tmp/claude-0/s/948675706019/scratchpad/';os.chdir(S);sys.path.insert(0,S)
from msget import grab
from PIL import Image,ImageFile
import numpy as np
ImageFile.LOAD_TRUNCATED_IMAGES=True
def t(n):
    p=f'groundmat/prev/{n}.jpg'
    if os.path.exists(f'prev/{n}.jpg') or os.path.exists(p): return ''
    try:
        im=Image.open(io.BytesIO(grab(n,'basecolor',1500000)));im.load();a=im.convert('RGB');W=a.width;x=np.asarray(a);nz=np.where(x.reshape(x.shape[0],-1).max(1)>0)[0];h=max(64,nz.max()+1 if len(nz) else 64)
        a.crop((0,0,W//2,min(h,W//2))).resize((512,max(1,int(512*min(h,W//2)/(W//2)))),Image.LANCZOS).save(p);return n+' ok'
    except Exception as e: return n+' ERR '+repr(e)[:90]
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(t,sys.argv[1:]):
        if r: print(r,end='; ',flush=True)
