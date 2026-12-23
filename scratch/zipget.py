import requests,struct,sys,zlib
u,off,csz,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
h=requests.get(u,headers={'Range':f'bytes={off}-{off+29}'},timeout=60).content
nl,el=struct.unpack('<HH',h[26:30]);st=off+30+nl+el
d=zlib.decompressobj(-15);f=open(out,'wb')
with requests.get(u,headers={'Range':f'bytes={st}-{st+csz-1}'},stream=True,timeout=60) as r:
    for c in r.iter_content(1<<20): f.write(d.decompress(c))
f.write(d.flush())
