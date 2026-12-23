import struct,sys
d=open(sys.argv[1],'rb').read();p=0
def g(f):
    global p; s=struct.calcsize('<'+f); r=struct.unpack_from('<'+f,d,p); p+=s; return r
def st():
    global p
    k=d[p]; p+=1; s=d[p:p+k]; p+=k; return s.decode()
n,=g('i')
want=set(map(int,sys.argv[2:]))
for _ in range(n):
    b=g('iii'); z=g('ff'); c=g('ff'); s=[st() for _ in range(4)]; m,=g('i'); S=[]
    for _ in range(m):
        t,k=g('BB'); S.append((chr(t),[(a[0]*.01+c[0],a[1]*.01+c[1],a[2]*.01+z[0]) for a in (g('hhh') for _ in range(k))]))
    if b[0] in want:
        print(b,z,s[0])
        for t,q in S:
            if t=='R' and len(q)<14: print(t,' '.join('(%.1f,%.1f,%.2f)'%v for v in q))
        print('wall tops',sorted({round(max(v[2] for v in q),2) for t,q in S if t=='W'}))
