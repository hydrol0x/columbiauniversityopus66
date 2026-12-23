import re,sys; sys.path.insert(0,'tools'); import light_fit as F
N=F.materials(); A={}
for l in sys.stdin:
    q=l.split('#')[0].split()
    if q: e=float(q[4]) if len(q)>4 else 1; A[q[0]]=[float(v)**e for v in q[1:4]]
p='src/world.cpp'; s=open(p).read(); i=s.index('const MatDef kMat[M_COUNT] = {'); i=s.index('{',i)+1; k=i; n=0; out=[]; depth=0
while True:       # walk the table row by row, stepping over comments
    if s.startswith('/*',k): k=s.index('*/',k)+2; continue
    if s.startswith('//',k): k=s.index('\n',k); continue
    c=s[k]
    if c=='{': a=k; depth=1
    if c=='}':
        if not depth: break
        depth=0; out.append((n,a,k)); n+=1
    k+=1
assert n==len(N)-1,(n,len(N))
for n,a,b in reversed(out):
    if N[n] in A:
        f=[t.strip() for t in re.sub(r'/\*.*?\*/','',s[a+1:b]).split(',')]; old=f[5:8]; f[5:8]=['%.4gf'%(float(v.rstrip('f'))*m) if '.' in '%.4g'%(float(v.rstrip('f'))*m) else '%d.f'%round(float(v.rstrip('f'))*m) for v,m in zip(f[5:8],A[N[n]])]; print('%-13s %s -> %s'%(N[n],old,f[5:8])); s=s[:a+1]+', '.join(f)+s[b:]
open(p,'w').write(s)
