import sys,struct,zlib,re,random
import numpy as np
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
S='PLACE/';sys.path.insert(0,S+'pyz');import brotli,zstandard
def planes(a): return a.T.tobytes()
def variants(raw,n,s):
    a=np.frombuffer(raw,np.uint8).reshape(n,s);out={}
    d=np.diff(a,axis=0,prepend=np.zeros((1,s),np.uint8));out['b8']=planes(d)
    if s%2==0:
        w=np.frombuffer(raw,'<u2').reshape(n,s//2);e=np.diff(w,axis=0,prepend=np.zeros((1,s//2),np.uint16)).astype('<i2');z=((e<<1)^(e>>15)).astype('<u2');out['w16']=planes(z.view(np.uint8).reshape(n,s))
    if s%4==0:
        w=np.frombuffer(raw,'<u4').reshape(n,s//4);e=np.diff(w,axis=0,prepend=np.zeros((1,s//4),np.uint32)).astype('<i4');z=((e<<1)^(e>>31)).astype('<u4');out['w32']=planes(z.view(np.uint8).reshape(n,s))
    out['raw']=planes(a); return out
def pick(raw,n,s):      # the best filter for each channel of four bytes by itself, as a header could say it
    if s%4: 
        v=variants(raw,n,s);return min(v.values(),key=lambda b:len(zlib.compress(b,5)))
    a=np.frombuffer(raw,np.uint8).reshape(n,s);r=[]
    for c in range(0,s,4):
        v=variants(a[:,c:c+4].tobytes(),n,4);r.append(min(v.values(),key=lambda b:len(zlib.compress(b,5))))
    return b''.join(r)
def job(x):
    k,A,B=x
    f=lambda b:(len(zlib.compress(b,9)),len(zstandard.ZstdCompressor(level=19).compress(b)),len(brotli.compress(b,quality=11,lgwin=24)))
    return k,len(A),f(A),f(B)
if __name__=='__main__':
    f=open(S+'rows.bin','rb');G=defaultdict(list);seen=set()
    while True:
        nm=f.read(40)
        if len(nm)<40: break
        kd,n,s,l=struct.unpack('<4I',f.read(16));raw=f.read(n*s);e=f.read(l);nm=nm.rstrip(b'\0').decode();k=re.match('[a-z]+',nm).group(0)
        G[k+(' index' if kd==105 else '')].append((raw,n,s,e))
    random.seed(3);jobs=[]
    for k,l in G.items():
        random.shuffle(l);A=[];B=[];z=0
        for raw,n,s,e in l:
            A.append(e);B.append(pick(raw,n,s) if 'index' not in k else min([e]+list(variants(raw,n,4).values()),key=lambda b:len(zlib.compress(b,5))));z+=len(e)
            if z>3e6: break
        jobs.append((k,b''.join(A),b''.join(B)))
        print(k,'rows',len(l),'meshopt MB',round(sum(len(x[3]) for x in l)/1e6,1),flush=True)
    with ProcessPoolExecutor(4) as X:
        print(f"{'kind':16s} sample MB | as now: deflate zstd brotli | planes: deflate zstd brotli   (now's deflate = 100)")
        for k,n,a,b in X.map(job,jobs): print(f"{k:16s} {n/1e6:6.2f} | "+' '.join(f'{x/a[0]*100:6.1f}' for x in a)+' | '+' '.join(f'{x/a[0]*100:6.1f}' for x in b))
