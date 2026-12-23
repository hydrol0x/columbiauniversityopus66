import struct,sys
D=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a05ad56abf295874b/assets/world/buildings.bin','rb').read(); p=0
def g(f):
    global p; v=struct.unpack_from('<'+f,D,p); p+=struct.calcsize('<'+f); return v if len(v)>1 else v[0]
def s():
    global p
    n=g('H') if STR==2 else g('i') if STR==4 else g('B'); t=D[p:p+n].decode('utf8','replace'); p+=n; return t
def load(st):
    global p,STR; STR=st; p=0; B={}
    for _ in range(g('i')):
        b,y,l=g('3i'); z0,z1,cx,cy=g('4f'); nm=[s() for _ in range(4)]; su=[]
        for _ in range(g('i')):
            t=chr(g('B')); k=g('B'); su.append((t,[(round(q[0]*.01+cx,2),round(q[1]*.01+cy,2),round(q[2]*.01+z0,2)) for q in (g('3h') for _ in range(k))]))
        B[b]=dict(year=y,lev=l,z0=z0,z1=z1,c=(cx,cy),nm=nm,s=su)
    return B
def L():
    for st in (4,2,1):
        try:
            b=load(st)
            if 1082706 in b: return b
        except Exception as e: pass
if __name__=='__main__':
    B=L()
    for q in sys.argv[1:]:
        b=B[int(q)]; print(q,b['nm'],b['year'],b['z0'],b['z1'],len(b['s']))
        for t,P in b['s']:
            if t=='R': xs=[a[0] for a in P]; ys=[a[1] for a in P]; zs=[a[2] for a in P]; print('  R x%.1f..%.1f y%.1f..%.1f z%.1f..%.1f n%d'%(min(xs),max(xs),min(ys),max(ys),min(zs),max(zs),len(P)))
