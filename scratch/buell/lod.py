import struct,sys
d=open('assets/world/buildings.bin','rb').read(); p=0
def g(f):
    global p
    s=struct.calcsize('<'+f); v=struct.unpack('<'+f,d[p:p+s]); p+=s; return v if len(v)>1 else v[0]
import re
src=open('src/world.cpp').read()
def st():
    global p
    n=g('H') if SL==2 else (g('i') if SL==4 else g('B')); s=d[p:p+n]; p+=n; return s.decode()
for SL in (1,2,4):
    p=0
    try:
        n=g('i'); B={}
        for _ in range(n):
            bin,yr,lv=g('iii'); z0,z1,cx,cy=g('ffff'); nm=[st() for _ in range(4)]; m=g('i'); S=[]
            for _ in range(m):
                t=chr(g('B')); k=g('B'); q=[(g('h')*.01+cx,g('h')*.01+cy,g('h')*.01+z0) for _ in range(k)]; S.append((t,q))
            B[bin]=(z0,z1,nm,S)
        break
    except Exception as e: print(SL,e)
z0,z1,nm,S=B[int(sys.argv[1])]; print(z0,z1,nm,len(S))
for t,q in S: print(t,' '.join('(%.2f,%.2f,%.2f)'%a for a in q))
