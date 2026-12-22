import struct,sys,math
d=open('/home/user/columbiauniversityopus66/assets/world/buildings.bin','rb').read();p=0
def g(f):
    global p;r=struct.unpack_from('<'+f,d,p);p+=struct.calcsize('<'+f);return r[0] if len(r)==1 else r
def st():
    global p
    n=g('H') if SL==2 else g('I') if SL==4 else g('B');s=d[p:p+n].decode('latin1');p+=n;return s
import re
src=open('/home/user/columbiauniversityopus66/src/world.cpp').read();i=src.find('std::string str(');print(src[i:i+150],file=sys.stderr)
SL=int(sys.argv[1]);want=set(map(int,sys.argv[2:]))
n=g('i')
for _ in range(n):
    b=g('i');y=g('i');l=g('i');z0,z1,cx,cy=g('4f');nm,mt,sty,ty=st(),st(),st(),st();m=g('i');S=[]
    for k in range(m):
        t=chr(g('B'));c=g('B');P=[]
        for j in range(c):x,yy,z=g('3h');P.append((x*.01+cx,yy*.01+cy,z*.01+z0))
        S.append((t,P))
    if b in want:
        print('==',b,nm,z0,z1,m)
        for t,P in S:
            print(t,' '.join('(%.2f,%.2f,%.2f)'%q for q in P))
