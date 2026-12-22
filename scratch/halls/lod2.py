import struct,sys
p='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a3176902dc485ee45/assets/world/buildings.bin'; d=open(p,'rb').read(); o=0
def g(f):
    global o
    r=struct.unpack_from('<'+f,d,o); o+=struct.calcsize('<'+f); return r[0] if len(r)==1 else r
def st():
    global o
    n=g('B') if MODE=='B' else g('H'); s=d[o:o+n]; o+=n; return s.decode('latin1')
for MODE in ('B','H'):
    o=0
    try:
        n=g('i'); W=None
        for k in range(n):
            bin,yr,lv=g('iii'); z0,z1,cx,cy=g('ffff'); nm=[st() for _ in range(4)]; m=g('i'); S=[]
            for q in range(m):
                t=chr(g('B')); c=g('B'); P=[(round(a*.01+cx,2),round(b*.01+cy,2),round(e*.01+z0,2)) for a,b,e in [g('hhh') for _ in range(c)]]; S.append((t,P))
            if bin==int(sys.argv[1]): print(nm,z0,z1,m); W=S
        break
    except Exception as e: print(MODE,e)
for t,P in W:
    zs=[p[2] for p in P]; xs=[p[0] for p in P]; ys=[p[1] for p in P]
    if t=='W' or max(zs)-min(zs)>1.5 and (len(set(zs))<=4): 
        if len(sys.argv)>2: print(t,'x',min(xs),max(xs),'y',min(ys),max(ys),'z',min(zs),max(zs))
    else: print(t,P if len(P)<14 else (len(P),min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)))
