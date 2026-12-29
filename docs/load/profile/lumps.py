import json,sys
from collections import defaultdict
P=json.load(open(sys.argv[1]));prof=P['profile'];T0=P['door'];off=P['off']
nodes={n['id']:n for n in prof['nodes']};par={c:n['id'] for n in prof['nodes'] for c in n.get('children',[])}
def path(i):
    r=[]
    while i in nodes: r.append(nodes[i]['callFrame']['functionName'] or '(anon)'); i=par.get(i)
    return frozenset(r)
cache={};t=prof['startTime'];op={};seg=defaultdict(list)
for s,d in zip(prof['samples'],prof['timeDeltas']):
    t+=d;now=t/1e3-off
    if s not in cache: cache[s]=path(s)
    p=cache[s]
    for f in list(op):
        if f not in p: a=op.pop(f); seg[f].append((a[1],a[0]))
    for f in p:
        if f in op: op[f][1]+=d/1e3
        else: op[f]=[now,d/1e3]
R=[]
for f,l in seg.items():
    l=[(m,s) for m,s in l if s>=T0]
    if not l: continue
    R.append((sum(m for m,_ in l),f,len(l),sorted(l,reverse=True)))
R.sort(reverse=True)
skip=('(root)','(idle)','(program)','js-to-wasm','wasm-to-js','runIter','MainLoop','callUser','(anon)','tick()')
print(f"{'sum ms':>7} {'>8ms':>5} longest (at s after the door)  what")
n=0
for tot,f,c,l in R:
    if f.startswith(skip): continue
    if l[0][0]<9: continue
    print(f"{tot:7.0f} {sum(m>8 for m,_ in l):5d}  "+', '.join(f'{m:.0f}@{(s-T0)/1e3:.1f}' for m,s in l[:5]).ljust(48),f[:90]); n+=1
    if n>=60: break
