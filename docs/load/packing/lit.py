import sys,struct,zlib
import numpy as np
from concurrent.futures import ProcessPoolExecutor
S='PLACE/';sys.path.insert(0,S+'pyz');import brotli
def L(n):
    d=open(S+'fx/assets/light/'+n+'.pak','rb').read();N,st=struct.unpack('<II',d[:8]);raw=np.cumsum(np.frombuffer(zlib.decompress(d[8:]),np.uint8).reshape(st,N//st),axis=1,dtype=np.uint8).T.reshape(-1);return d,st,raw
def m(b): return len(zlib.compress(b,9)),len(brotli.compress(b,quality=11,lgwin=24))
def go(n):
    d,st,raw=L(n);nx,ny,nz=struct.unpack('<iii',raw[:12].tobytes());head=48;cells=nx*ny*nz;body=raw[head:];bpc=body.size/cells;o=[f'{n} {len(d)/1e6:.2f} MB stride {st} grid {nx}x{ny}x{nz} bytes a cell {bpc:.3f}']
    o.append('now '+str(m(zlib.decompress(d[8:]))))
    if abs(bpc-round(bpc))<1e-3:
        b=int(round(bpc));a=body[:cells*b].reshape(nz,ny,nx,b)
        for nm,dt in (('u8',np.uint8),('u16',np.uint16),('u32',np.uint32)):
            q=np.dtype(dt).itemsize
            if b%q: continue
            w=a.reshape(nz,ny,nx,b).copy().view(dt)
            for ax in ((2,),(1,2),(0,2),(0,1,2)):
                e=w
                for x in ax: e=np.diff(e,axis=x,prepend=np.zeros_like(np.take(e,[0],axis=x)))
                if q>1: s=e.astype({2:np.int16,4:np.int32}[q]);e=((s<<1)^(s>>(8*q-1))).astype(dt)
                v=e.reshape(cells,-1).view(np.uint8).reshape(cells,b).T.tobytes();z=len(zlib.compress(v,6));o.append((z,nm,ax,v))
        best=min((x for x in o if isinstance(x,tuple)),key=lambda x:x[0]);r=m(best[3]);return o[0]+' | '+o[1]+f' | best {best[1]} axes {best[2]} {r}'
    return ' | '.join(map(str,o))
if __name__=='__main__':
    with ProcessPoolExecutor(4) as X:
        for r in X.map(go,['gi0_sky','gi0_open','gi1_sky','gi1_open','sun_10','gi0_lamps']): print(r)
