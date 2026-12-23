"""Fetch single images out of MatSynth parquet pages by hopping PNG signatures inside the snappy stream."""
import json,sys,os,struct,io,re,concurrent.futures as cf
from hfrange import RF
import pyarrow.parquet as pq
from PIL import Image,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=True
Image.MAX_IMAGE_PIXELS=None
SIG=b'\x89PNG\r\n\x1a\n'
IDX={}
for r in json.load(open('raw/matsynth.json')): IDX.setdefault(r['name'],r)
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
def preview(name):
    p=f'prev/{name}.jpg'
    if os.path.exists(p): return p
    b=grab(name,'basecolor',1200000)
    im=Image.open(io.BytesIO(b));im.load();a=im.convert('RGB');W=a.width
    # keep the decoded rows only
    import numpy as np
    x=np.asarray(a);nz=np.where(x.reshape(x.shape[0],-1).max(1)>0)[0];h=max(64,nz.max()+1 if len(nz) else 64)
    a.crop((0,0,W//2,min(h,W//2))).resize((512,max(1,int(512*min(h,W//2)/(W//2)))),Image.LANCZOS).save(p);return p
if __name__=='__main__':
    os.makedirs('prev',exist_ok=True)
    def t(n):
        try: return preview(n)
        except Exception as e: return n+' ERR '+repr(e)[:90]
    with cf.ThreadPoolExecutor(6) as ex:
        for r in ex.map(t,sys.argv[1:]): print(r)
