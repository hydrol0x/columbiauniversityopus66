# every line of the campus plan where two different ground surfaces meet, with length and place -> left.csv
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
geo=[]
for e in C.EDGING:
    if e['k'] in('strip','border','band'): p=e['p']; geo.append(LineString([p[:2],p[2:]]).buffer((e.get('w') or .0)/2+.12))
    if e['k']=='kerb': geo.append(LineString(e['p']+([e['p'][0]] if e['closed'] else [])).buffer(.45))
geo.append(box(-113,-115.3,-49,-94.2)); geo.append(box(-49,-115.3,113,-94.2))
walls=unary_union([walls]+geo); left=collections.Counter()
T=STRtree([g for _,_,g in L]); tot=collections.Counter(); rows=[]
for i,(s,z,g) in enumerate(L):
    for j in T.query(g):
        if j<=i or L[j][0]==s: continue
        b=g.boundary.intersection(L[j][2].buffer(.004)); 
        if b.length<.3: continue
        k='|'.join(sorted((s,L[j][0]))); w=b.intersection(walls).length; tot[k]+=b.length; left[k]+=b.length-w; c=b.bounds; rows.append((b.length,k,z,L[j][1],*[round(q,1) for q in c],round(w/b.length,2)))
rows.sort(key=lambda r:-r[0]*(1-r[-1])); open('/tmp/claude-0/s/948675706019/scratchpad/edging/left.csv','w').write('length,pair,zone1,zone2,x0,y0,x1,y1,kerb_share\n'+'\n'.join(','.join(str(round(q,1)) if isinstance(q,float) else str(q) for q in r) for r in rows))
print(len(rows),round(sum(tot.values())),'m in all, without a divider',round(sum(left.values()))); print([f'{v:.0f} {k}' for k,v in left.most_common(40)])
