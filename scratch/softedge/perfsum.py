import re,sys
R={}
for f in sys.argv[1:]:
    cur=None; c={}
    for l in open(f):
        l=l.strip()
        if l in('with','no edges','no litter'): cur=l; c[cur]=0; continue
        d=dict((a,float(b)) for a,b in re.findall(r'(\S+) (\d+\.\d+)',l))
        if 'gbuffer' in d: R.setdefault((cur,c[cur]//3),[]).append(d['gbuffer']); c[cur]+=1
V=['walk','lawn','low','butler','revson','street']
for v in range(6): print(V[v],{n:round(min(R[(n,v)]),2) for n in('with','no edges','no litter')})
