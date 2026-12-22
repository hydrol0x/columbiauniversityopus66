import re,sys
W='/tmp/claude-0/s/948675706019/scratchpad/walls/'
def rd(f):
    d={}
    for l in open(W+f):
        m=re.match(r'(\S+)\s+(\S+)s\s+(\d+) px\s+footage\s+(\d+)\s+(\d+)\s+(\d+)\s+render\s+(\d+)\s+(\d+)\s+(\d+)',l)
        if m: g=m.groups(); d[(g[0],g[1])]=(int(g[2]),[int(x) for x in g[3:6]],[int(x) for x in g[6:9]])
    return d
a,b=rd('col_old.txt'),rd(sys.argv[1]); T={}
for k in a:
    if k in b: T.setdefault(k[0],[]).append((min(a[k][0],b[k][0]),a[k],b[k],k[1]))
for m,r in sorted(T.items()):
    w=sum(x[0] for x in r); lin=lambda c:[(v/255)**2.2 for v in c]
    f=[sum(x[0]*lin(x[1][1])[i] for x in r)/w for i in range(3)]; o=[sum(x[0]*lin(x[1][2])[i] for x in r)/w for i in range(3)]; n=[sum(x[0]*lin(x[2][2])[i] for x in r)/w for i in range(3)]
    print(f'{m:14} {len(r)} frames {w:7} px  new/old '+' '.join('%.2f'%(n[i]/o[i]) for i in range(3))+'   footage/old '+' '.join('%.2f'%(f[i]/o[i]) for i in range(3))+'   footage/new '+' '.join('%.2f'%(f[i]/n[i]) for i in range(3)))
