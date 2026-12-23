"""get.py CHANNELS NAMES: full 4096 px scans, saved the way cook_walls.py reads them"""
import sys,json,os,concurrent.futures as cf,numpy as np,cv2
sys.path.insert(0,os.getcwd()+'/tools'); import fetch_scans as F
S='/tmp/claude-0/s/948675706019/scratchpad/'; O=S+'texbrick/src/'
for r in json.load(open(S+'raw/matsynth.json')): F.IDX.setdefault(r['name'],dict(file=r['file'],i=r['i'],name=r['name'],license=r['metadata']['license']))
def one(a):
    n,c=a; e='png' if c=='displacement' else 'jpg'; p=O+f'{n}.{c}.{e}'
    if os.path.exists(p): return p
    for _ in range(3):
        try:
            assert F.IDX[n]['license']=='CC0'; im=cv2.imdecode(np.frombuffer(F.grab(n,c),np.uint8),cv2.IMREAD_UNCHANGED)
            if c in('roughness','displacement') and im.ndim==3: im=im[...,0]
            cv2.imwrite(p,im if c=='displacement' else im,[cv2.IMWRITE_JPEG_QUALITY,95] if e=='jpg' else []); return f'{n}.{c} {im.shape} {im.dtype}'
        except Exception as x: err=repr(x)[:100]
    return f'{n}.{c} FAILED {err}'
with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(one,[(n,c) for n in sys.argv[2:] for c in sys.argv[1].split(',')]): print(r,flush=True)
