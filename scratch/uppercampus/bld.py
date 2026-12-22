import struct,sys
d=open('assets/world/buildings.bin','rb').read(); p=0
def g(f):
    global p; r=struct.unpack_from('<'+f,d,p); p+=struct.calcsize('<'+f); return r[0] if len(r)==1 else r
def st():
    global p; n=g('B'); s=d[p:p+n].decode(); p+=n; return s
B={}
for k in range(g('i')):
    b=g('iiiffff'); nm=[st() for _ in range(4)]; S=[]
    for _ in range(g('i')):
        t,n=g('BB'); S.append((t,[(lambda q:(round(q[0]*.01+b[5],2),round(q[1]*.01+b[6],2),round(q[2]*.01+b[3],2)))(g('hhh')) for _ in range(n)]))
    B.setdefault(b[0],[]).append((b,nm,S))
if __name__=='__main__':
    for a in sys.argv[1:]:
        for b,nm,S in B[int(a)]:
            print(b,nm); 
            for t,q in S:
                if min(v[2] for v in q)<48: print(t,[(v[0],v[1],v[2]) for v in q])
