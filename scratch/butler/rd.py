import struct,sys,math
d=open('/home/user/columbiauniversityopus66/assets/world/buildings.bin','rb').read(); p=0
def g(f):
    global p; r=struct.unpack_from('<'+f,d,p); p+=struct.calcsize('<'+f); return r if len(r)>1 else r[0]
def st():
    global p
    # guess: Reader.str: uint8/uint16 length
    n=g('B'); s=d[p:p+n]; p+=n; return s.decode('latin1')
n=g('i')
def rd(want):
    global p
    for _ in range(n):
        bin,yr,lv=g('iii'); z0,z1,cx,cy=g('ffff'); q=[st() for _ in range(4)]; m=g('i'); S=[]
        for _ in range(m):
            t=chr(g('B')); k=g('B'); S.append((t,[(lambda a:(a[0]*.01+cx,a[1]*.01+cy,a[2]*.01+z0))(g('hhh')) for _ in range(k)]))
        if bin==want: return S,(yr,lv,z0,z1,q)
S,i=rd(int(sys.argv[1])); print(i,len(S))
for t,P in S:
    if t=='W':
        nx=ny=0
        for a,b in zip(P,P[1:]+P[:1]): nx+=(a[1]-b[1])*(a[2]+b[2]); ny+=(a[2]-b[2])*(a[0]+b[0])
        L=math.hypot(nx,ny) or 1
        if L<1: continue
        xs=[a[0] for a in P]; ys=[a[1] for a in P]; zs=[a[2] for a in P]
        print('W n(%+.0f,%+.0f) x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f'%(nx/L,ny/L,min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)))
    else:
        xs=[a[0] for a in P]; ys=[a[1] for a in P]; zs=[a[2] for a in P]
        print(t,len(P),'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f'%(min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)))
