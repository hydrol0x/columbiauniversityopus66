import struct,sys
d=open('assets/world/buildings.bin','rb').read();p=0
def g(f):
    global p;n=struct.calcsize('<'+f);v=struct.unpack('<'+f,d[p:p+n]);p+=n;return v if len(v)>1 else v[0]
def st():
    global p;n=d[p];p+=1;s=d[p:p+n].decode('latin1');p+=n;return s
n=g('i');out={}
for _ in range(n):
    b=dict(bin=g('i'),year=g('i'),lv=g('i'),z0=g('f'),z1=g('f'),cx=g('f'),cy=g('f'),name=st(),mat=st(),style=st(),type=st());m=g('i');S=[]
    for _ in range(m):
        t=chr(d[p]);k=d[p+1];p+=2;P=[]
        for _ in range(k):x,y,z=g('hhh');P.append((round(x*.01+b['cx'],2),round(y*.01+b['cy'],2),round(z*.01+b['z0'],2)))
        S.append((t,P))
    if b['bin']==int(sys.argv[1]):
        print(b)
        for t,P in sorted(S,key=lambda s:(s[0],max(q[2] for q in s[1]))):
            print(t,P if len(P)<9 else (len(P),'x',min(q[0] for q in P),max(q[0] for q in P),'y',min(q[1] for q in P),max(q[1] for q in P),'z',min(q[2] for q in P),max(q[2] for q in P)) if len(P)>24 else P)
