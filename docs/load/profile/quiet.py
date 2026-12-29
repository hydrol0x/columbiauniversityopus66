import json,sys
from collections import defaultdict
def load(f):
    P=json.load(open(f));prof=P['profile'];nodes={n['id']:n for n in prof['nodes']};par={c:n['id'] for n in prof['nodes'] for c in n.get('children',[])}
    c={}
    def path(i):
        r=[]
        while i in nodes: r.append(nodes[i]['callFrame']['functionName'] or '(anon)'); i=par.get(i)
        return r
    inc=defaultdict(float);sel=defaultdict(float);tot=0
    for s,d in zip(prof['samples'],prof['timeDeltas']):
        if s not in c: c[s]=path(s)
        p=c[s];sel[p[0]]+=d/1e3;tot+=d/1e3
        for f in set(p): inc[f]+=d/1e3
    return inc,sel,tot
a=load(sys.argv[1]);b=load(sys.argv[2]);na,nb=float(sys.argv[3]),float(sys.argv[4])
print('ms a picture: tick',round(a[0]['tick()']/na,2),round(b[0]['tick()']/nb,2))
for w,k in (('with what it calls',0),('by itself',1)):
    print('---',w,': new | old, ms a picture'); ks=set(a[k])|set(b[k]); D=sorted(ks,key=lambda f:-(a[k][f]/na-b[k][f]/nb))
    for f in D[:26]:
        x,y=a[k][f]/na,b[k][f]/nb
        if x-y>.04: print(f'{x:7.2f} {y:7.2f}  {f[:110]}')
