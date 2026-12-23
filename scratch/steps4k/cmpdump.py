import sys,collections
D='/tmp/claude-0/s/948675706019/scratchpad/steps4k/'
MN=[]
def rd(f):
    I=collections.defaultdict(list);V=collections.defaultdict(list)
    for l in open(D+f):
        t=l.split()
        if t[0] in 'IL': I[(t[1],round(float(t[2]),1),round(float(t[3]),1))].append((float(t[4]),float(t[5])))
        else: V[(int(t[1]),round(float(t[2]),2),round(float(t[3]),2))].append((float(t[4]),float(t[5])))
    return I,V
I0,V0=rd('dump0.txt');I1,V1=rd(sys.argv[1])
c=collections.defaultdict(list)
for k,a in I1.items():
    b=I0.get(k)
    if not b: continue
    for (z1,g1),(z0,g0) in zip(sorted(a),sorted(b)):
        dg=g1-g0;dz=z1-z0
        if abs(dg)>.03 and abs(dz-dg)>.03 and z0-g0<8: c[k[0]].append((k[1],k[2],round(z0,2),round(z0-g0,2),round(dg,2),round(dz,2)))
print('--- instances that did not follow'); 
for n,l in sorted(c.items(),key=lambda t:-len(t[1])): print(n,len(l),l[:5])
print('--- instances with changed place'); d=collections.Counter(k[0] for k in I1 if k not in I0); print(d.most_common(20))
# static: vertices that touched the ground (or stood just over it) and do not now
cl=collections.defaultdict(list)
for k,a in V1.items():
    b=V0.get(k)
    if not b: continue
    g0=b[0][1];g1=a[0][1]
    if abs(g1-g0)<.04: continue
    lo0=min(z for z,_ in b); lo1=min(z for z,_ in a)
    if g1-g0<0 and lo1>g1+.03 and lo0<g0+.02: cl[(k[0],round(k[1]/6)*6,round(k[2]/6)*6)].append((k[1],k[2],round(lo1-g1,2),round(lo1-lo0,2)))
print('--- static bottoms left hanging'); 
for n,l in sorted(cl.items(),key=lambda t:(t[0][1],t[0][2])): print(n,len(l),max(l,key=lambda t:t[2]))
