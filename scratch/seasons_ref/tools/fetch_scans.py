#!/usr/bin/env python3
"""Fetch the CC0 scans that tools/cook_ground.py works from.

  python3 -I tools/fetch_scans.py OUTDIR [names]        (needs requests, pyarrow, numpy, opencv; about 60 MB of traffic a material)
The ambientCG, Poly Haven and ShareTextures scans are read from the MatSynth collection (huggingface.co/datasets/gvecchio/MatSynth), whose parquet files hold
4096 px PNGs of 5 to 30 MB back to back. Only the wanted pictures are streamed: the page is searched for PNG signatures, and the snappy stream is picked up at a
fragment boundary. Only entries whose own licence field says CC0 are taken. Writes NAME.basecolor|normal|roughness|displacement.png at 2048 px; displacement
keeps its 16 bits (as 8-bit pictures the height maps come out flat). An index of names is built once in OUTDIR/index.json (a few minutes)."""
import concurrent.futures as cf, io, json, os, struct, sys, time
import cv2, numpy as np, pyarrow.parquet as pq, requests
NAMES = """acg_paving_stones_026 acg_asphalt_010 acg_asphalt_015 acg_asphalt_025_a th_asphalt_002 th_brushed_concrete acg_concrete_016 th_granular_concrete acg_bark_009 acg_bark_007 acg_bark_006 st_asphalt_008 acg_bark_010 st_tree_bark_011 st_bark_012 th_bark_willow_002 th_sakura_bark
ms_ground_037__stylized_15_grass th_wood_chips th_gravel_stones acg_wood_053""".split()
SIG = b'\x89PNG\r\n\x1a\n'; IDX = {}
S=requests.Session()
B='https://huggingface.co/datasets/gvecchio/MatSynth/resolve/main/'
class RF(io.RawIOBase):
    """seekable remote file; small tail cache for the parquet footer"""
    def __init__(s,path):
        s.path=path;s.url=None;s.pos=0;s.n=None;s.got=0;s.cache=[];s.res()
    def res(s):
        r=S.get(B+s.path,headers={'Range':'bytes=0-0'},allow_redirects=False,timeout=30)
        s.url=r.headers['location'];s.n=int(r.headers['x-linked-size'])
    def seekable(s):return True
    def readable(s):return True
    def tell(s):return s.pos
    def seek(s,o,w=0): s.pos=o if w==0 else (s.pos+o if w==1 else s.n+o);return s.pos
    def read(s,k=-1):
        if k<0:k=s.n-s.pos
        if k==0:return b''
        a,b=s.pos,min(s.pos+k,s.n)
        for (ca,d) in s.cache:
            if a>=ca and b<=ca+len(d): s.pos=b;return d[a-ca:b-ca]
        fa=max(0,s.n-200000) if a>s.n-200000 else a
        for t in range(5):
            try:
                r=S.get(s.url,headers={'Range':f'bytes={fa}-{b-1 if fa==a else s.n-1}'},timeout=60)
                if r.status_code==206: break
                s.res()
            except requests.RequestException: time.sleep(1+t)
        d=r.content;s.got+=len(d)
        if fa!=a or fa>=s.n-200000: s.cache.append((fa,d)); s.pos=b;return d[a-fa:b-fa]
        s.pos=b;return d
def unsnap(b,limit=None):
    """decode snappy tags starting at a fragment boundary"""
    out=bytearray();p=0;n=len(b)
    while p<n and (limit is None or len(out)<limit):
        t=b[p];p+=1;k=t&3
        if k==0:
            L=t>>2
            if L>=60:
                e=L-59;L=int.from_bytes(b[p:p+e],'little');p+=e
            L+=1;out+=b[p:p+L];p+=L
        else:
            if k==1: L=((t>>2)&7)+4;o=((t>>5)<<8)|b[p];p+=1
            elif k==2: L=(t>>2)+1;o=b[p]|b[p+1]<<8;p+=2
            else: L=(t>>2)+1;o=int.from_bytes(b[p:p+4],'little');p+=4
            if o==0 or o>len(out): raise ValueError('bad copy')
            s=len(out)-o
            if o>=L: out+=out[s:s+L]
            else:
                for i in range(L): out.append(out[s+i])
    return out
def align(b,before):
    """find a validated fragment boundary at or before `before`"""
    p=b.rfind(b'\xf4\xff\xff',0,before)
    while p>=0:
        try:
            q=p;ok=0
            for _ in range(3):
                # walk one 64k fragment
                u=0;r=q
                while u<65536:
                    t=b[r];r+=1;k=t&3
                    if k==0:
                        L=t>>2
                        if L>=60: e=L-59;L=int.from_bytes(b[r:r+e],'little');r+=e
                        L+=1;r+=L;u+=L
                    elif k==1: u+=((t>>2)&7)+4;r+=1
                    elif k==2: u+=(t>>2)+1;r+=2
                    else: raise ValueError
                if u!=65536: raise ValueError
                q=r;ok+=1
            return p
        except (ValueError,IndexError): pass
        p=b.rfind(b'\xf4\xff\xff',0,p)
    return -1
def grab(name,col,maxbytes=None):
    r=IDX[name];f=RF(r['file']);m=pq.ParquetFile(f).metadata.row_group(0)
    c=[m.column(i) for i in range(m.num_columns) if m.column(i).path_in_schema==col+'.bytes'][0]
    pos=c.data_page_offset if c.dictionary_page_offset is None or True else 0
    # the big page may be the dictionary page
    lo=min(x for x in (c.dictionary_page_offset,c.data_page_offset) if x);end=lo+c.total_compressed_size
    f.seek(lo);w=f.read(200);s=lo+w.find(SIG)
    assert w.find(SIG)>0,'no png at start'
    L=struct.unpack('<I',w[s-lo-4:s-lo])[0]
    for k in range(r['i']):
        est=s+L+3*(L//65536);back=30000+L//60;found=-1
        while found<0:
            a=max(s+8,est-back);f.seek(a);w=f.read(min(est+3000,end)-a);j=w.find(SIG)
            if j>=4: found=a+j;L=struct.unpack('<I',w[j-4:j])[0]
            else:
                back*=6
                if back>60e6: raise RuntimeError('lost')
        s=found
    want=L if maxbytes is None else min(L,maxbytes)
    a=max(lo,s-200000);f.seek(a);w=f.read(int(min(s+want+3*(want//65536)+200000,end)-a))
    if r['i']==0 or s-lo<200000:
        st=lo-a;hdr=w[st:st+200]
        # skip thrift page header: snappy preamble is a varint equal to the uncompressed size; locate tag start before signature
        for q in range(st+8,s-a):
            try:
                d=unsnap(w[q:q+70000],65536)
                j=d.find(SIG)
                if 4<=j<80 and struct.unpack('<I',d[j-4:j])[0]>1000: break
            except Exception: pass
        p=q
    else: p=align(w,s-a+1)
    if p<0: raise RuntimeError('no align')
    # decode, tolerating a cut tail
    d=unsnap(w[p:],(s-a-p)+want+70000);j=d.find(SIG)
    return bytes(d[j:j+want])
def index(out):
    p = os.path.join(out, 'index.json')
    if not os.path.exists(p):
        files = [f'data/train-{i:05d}-of-00431.parquet' for i in range(431)]
        def one(f):
            for k in range(4):
                try: t = pq.ParquetFile(RF(f)).read_row_group(0, columns=['name', 'metadata']).to_pylist(); return [dict(file=f, i=i, name=x['name'], license=x['metadata']['license']) for i, x in enumerate(t)]
                except Exception as e: err = e; time.sleep(1 + k)
            print('index:', f, repr(err)[:80]); return []
        with cf.ThreadPoolExecutor(6) as ex: rows = [x for q in ex.map(one, files) for x in q]
        json.dump(rows, open(p, 'w'))
    for r in json.load(open(p)): IDX.setdefault(r['name'], r)
def one(a):
    out, n, c = a; p = f'{out}/{n}.{c}.png'
    if os.path.exists(p): return f'{n}.{c}: there'
    for _ in range(2):
        try:
            im = cv2.imdecode(np.frombuffer(grab(n, c), np.uint8), cv2.IMREAD_UNCHANGED); top = 65535 if im.dtype == np.uint16 else 255; f = cv2.resize(im.astype(np.float32), (2048, 2048), interpolation=cv2.INTER_AREA); f = f[..., 0] if c in ('roughness', 'displacement') and f.ndim == 3 else f[..., :3] if f.ndim == 3 else f
            cv2.imwrite(p, np.clip(f + .5, 0, top).astype(im.dtype), [cv2.IMWRITE_PNG_COMPRESSION, 5]); return f'{n}.{c}: {im.shape} {im.dtype} {im.min()}..{im.max()}'
        except Exception as e: err = repr(e)[:90]
    return f'{n}.{c}: FAILED {err}'
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); index(out); want = sys.argv[2:] or NAMES; jobs = []
    for n in want:
        if n not in IDX: print(n, 'is not in the collection'); continue
        if IDX[n]['license'] != 'CC0': print(n, 'is not CC0, skipped:', IDX[n]['license']); continue
        jobs += [(out, n, c) for c in ('basecolor', 'normal', 'roughness', 'displacement')]
    with cf.ThreadPoolExecutor(4) as ex:
        for r in ex.map(one, jobs): print(r, flush=True)
