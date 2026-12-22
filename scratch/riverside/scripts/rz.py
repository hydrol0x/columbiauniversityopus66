import requests,struct,sys,zlib
S=requests.Session();S.headers['User-Agent']='campus-recreation/1.0';S.headers['Accept-Encoding']='identity'
B='https://data.cityofnewyork.us/api/views/7sc8-jtbz/files/'
U=dict(be=B+'a43310be-e215-4f65-8fec-707be53bfc1c?filename=Bare_Earth_Topographic_Hydroflattened.zip',hh=B+'70ab3695-bf4e-4150-b8b5-c3590042ba57?filename=Highest_Hit.zip',laz=B+'dfe8b336-0307-4235-b00e-2742d8ac552a?filename=TopoBathymetric_Classified_LAZ.zip',dd=B+'ab0bdbb4-7acc-4182-8ad7-507b3ddd303b?filename=dd.zip')
def rng(u,a,b):
    for k in range(5):
        r=S.get(u,headers={'Range':f'bytes={a}-{b}'},timeout=120)
        if r.status_code==206: return r.content,int(r.headers['Content-Range'].split('/')[1])
        import time;time.sleep(3+3*k)
    raise SystemExit(f'HTTP {r.status_code}')
def listing(u):
    _,n=rng(u,0,9);t,_=rng(u,n-70000,n-1);i=t.rfind(b'PK\x05\x06');sz,off=struct.unpack('<II',t[i+12:i+20])
    j=t.rfind(b'PK\x06\x06')
    if j>=0: sz,off=struct.unpack('<QQ',t[j+40:j+56])
    cd,_=rng(u,off,off+sz-1);p=0;out=[]
    while cd[p:p+4]==b'PK\x01\x02':
        m,=struct.unpack('<H',cd[p+10:p+12]);c,uz=struct.unpack('<II',cd[p+20:p+28]);nl,el,cl=struct.unpack('<HHH',cd[p+28:p+34]);lo,=struct.unpack('<I',cd[p+42:p+46])
        ex=cd[p+46+nl:p+46+nl+el];q=0
        while q+4<=len(ex):
            h,l=struct.unpack('<HH',ex[q:q+4])
            if h==1:
                v=list(struct.unpack(f'<{l//8}Q',ex[q+4:q+4+l//8*8]))
                if uz==0xffffffff: uz=v.pop(0)
                if c==0xffffffff: c=v.pop(0)
                if lo==0xffffffff: lo=v.pop(0)
            q+=4+l
        out.append((cd[p+46:p+46+nl].decode(),m,c,uz,lo));p+=46+nl+el+cl
    return out
def fetch(u,e,path):
    nm,m,c,uz,lo=e;h,_=rng(u,lo,lo+29);nl,el=struct.unpack('<HH',h[26:30]);st=lo+30+nl+el
    d=zlib.decompressobj(-15) if m==8 else None;f=open(path,'wb');a=st
    while a<st+c:
        b=min(st+c,a+(8<<20))-1;x,_=rng(u,a,b);f.write(d.decompress(x) if d else x);a=b+1
    if d: f.write(d.flush())
    f.close()
if __name__=='__main__':
    import json
    for k in sys.argv[1:]:
        L=listing(U[k]);json.dump(L,open(f'raw/zip_{k}.json','w'));print(k,len(L))
        for l in L[:6]: print('  ',l)
