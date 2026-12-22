import requests,io,time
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
