import sys
from bl import load
B=load()
def area(p): return abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2)
for bn in map(int,sys.argv[2:]):
    b=[x for x in B if x['bin']==bn][0]; print('##',b['name'],bn,b['z0'],b['z1'])
    R=sorted([p for t,p in b['S'] if t=='R'],key=area,reverse=True)
    for p in R[:int(sys.argv[1])]: print(' %.0fm2'%area(p),' '.join('(%.1f,%.1f,%.1f)'%tuple(q) for q in p[:18]))
