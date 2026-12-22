import struct,sys
d=open('/home/user/columbiauniversityopus66/assets/world/buildings.bin','rb').read();p=0
def g(f):
    global p; v=struct.unpack_from('<'+f,d,p); p+=struct.calcsize('<'+f); return v if len(v)>1 else v[0]
n=g('i')
# string format guess
def s():
    global p
    k=g('B'); r=d[p:p+k]; p+=k; return r.decode('latin1')
want=int(sys.argv[1])
for _ in range(n):
    b=g('iii');z0,z1,cx,cy=g('ffff');nm=[s() for _ in range(4)];m=g('i')
    for _ in range(m):
        t=g('B');k=g('B');P=[g('hhh') for _ in range(k)]
        if b[0]==want: print(chr(t),[(round(x*.01+cx,2),round(y*.01+cy,2),round(z*.01+z0,2)) for x,y,z in P])
    if b[0]==want: print(b,z0,z1,cx,cy,nm); break
