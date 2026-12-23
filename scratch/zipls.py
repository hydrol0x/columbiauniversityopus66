import requests,struct,sys
u=sys.argv[1]
s=requests.Session()
n=int(s.head(u).headers['Content-Length'])
def rng(a,b): return s.get(u,headers={'Range':f'bytes={a}-{b}'},timeout=60).content
t=rng(n-65600,n-1); i=t.rfind(b'PK\x05\x06')
sz,off=struct.unpack('<II',t[i+12:i+20])
cd=rng(off,off+sz-1);p=0
while cd[p:p+4]==b'PK\x01\x02':
    m,=struct.unpack('<H',cd[p+10:p+12]);c,uz=struct.unpack('<II',cd[p+20:p+28]);nl,el,cl=struct.unpack('<HHH',cd[p+28:p+34]);lo,=struct.unpack('<I',cd[p+42:p+46])
    print(cd[p+46:p+46+nl].decode(),m,c,uz,lo);p+=46+nl+el+cl
