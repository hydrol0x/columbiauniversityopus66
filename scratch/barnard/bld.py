import struct,sys,math
d=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a29814c83781ba031/assets/world/buildings.bin','rb').read()
p=0
def g(f):
    global p
    v=struct.unpack_from('<'+f,d,p); p+=struct.calcsize('<'+f); return v if len(v)>1 else v[0]
def st():
    global p
    n=g('B'); s=d[p:p+n].decode('utf8','replace'); p+=n; return s
want=int(sys.argv[1])
for _ in range(g('i')):
    b,y,l=g('iii'); z0,z1,cx,cy=g('ffff'); nm=[st() for _ in range(4)]; S=[]
    for _ in range(g('i')):
        t=chr(g('B')); k=g('B'); S.append((t,[tuple(q*.01+o for q,o in zip(g('hhh'),(cx,cy,z0))) for _ in range(k)]))
    if b==want:
        print(b,y,l,z0,z1,cx,cy,nm)
        for t,P in S:
            if t=='W':
                q=[(round(a,1),round(b_,1)) for a,b_,c in P]; zz=[c for *_,c in P]; print('W',sorted(set(q)),round(min(zz),1),round(max(zz),1))
            else: print(t,[(round(a,1),round(b_,1),round(c,1)) for a,b_,c in P])
