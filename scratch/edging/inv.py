# every line of the campus plan where two different ground surfaces meet, with length and place -> lines.csv
import sys,collections; sys.path.insert(0,sys.argv[1]+'/tools')
import campus_layout as C
from shapely.geometry import box,LineString
from shapely.ops import unary_union,linemerge
from shapely import STRtree
L=[];cl=None
for s,z,g in reversed(C.S):
    g=g.buffer(0); g2=g if cl is None else g.difference(cl); cl=g if cl is None else cl.union(g)
    if not g2.is_empty: L.append((s,z,g2))
ST=unary_union([box(*s['r']) for s in C.STAIRS]); L=[(s,z,g.difference(ST)) for s,z,g in L]
walls=unary_union([LineString(w['p']).buffer(w['t']/2+.25) for w in C.WALLS if len(w['p'])>1])
T=STRtree([g for _,_,g in L]); tot=collections.Counter(); rows=[]
for i,(s,z,g) in enumerate(L):
    for j in T.query(g):
        if j<=i or L[j][0]==s: continue
        b=g.boundary.intersection(L[j][2].buffer(.004)); 
        if b.length<.3: continue
        k='|'.join(sorted((s,L[j][0]))); w=b.intersection(walls).length; tot[k]+=b.length; c=b.bounds; rows.append((b.length,k,z,L[j][1],*[round(q,1) for q in c],round(w/b.length,2)))
rows.sort(reverse=True); open('/tmp/claude-0/s/948675706019/scratchpad/edging/lines.csv','w').write('length,pair,zone1,zone2,x0,y0,x1,y1,kerb_share\n'+'\n'.join(','.join(str(round(q,1)) if isinstance(q,float) else str(q) for q in r) for r in rows))
print(len(rows),'lines',round(sum(tot.values())),'m'); [print(f'{v:7.0f} {k}') for k,v in tot.most_common(45)]
