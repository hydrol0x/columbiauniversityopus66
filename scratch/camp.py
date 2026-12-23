from bl import load
import collections
B=load()
def area(p): return sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2
out=[]
for b in B:
    x,y=b['c']
    if not(-130<x<235 and -275<y<215): continue
    R=[p for t,p in b['S'] if t=='R']; 
    if not R: continue
    xs=[q[0] for p in R for q in p];ys=[q[1] for p in R for q in p]
    lev=collections.Counter()
    for p in R:
        z=[q[2] for q in p]
        if max(z)-min(z)<.3: lev[round(sum(z)/len(z),1)]+=abs(area(p))
        else: lev['s%.1f-%.1f'%(min(z),max(z))]+=abs(area(p))
    out.append((b['name'][:30],b['bin'],b['year'],'%.1f'%b['z0'],'%.1f'%b['z1'],'x %.1f..%.1f y %.1f..%.1f'%(min(xs),max(xs),min(ys),max(ys)),' '.join(f'{k}:{v:.0f}' for k,v in lev.most_common(7))))
for o in sorted(out,key=lambda o:o[0]): print(*o,sep=' | ')
