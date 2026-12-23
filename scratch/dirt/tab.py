# tab.py STATS [STATS2]: spread by view, clean views only
import json,sys,numpy as np
BAD={'tour:178':'car','tour:308':'fence','kid:2024':'tree shadow','tour:1252':'out of register','kid:806':'person'}   # looked at in s1.jpg, s2.jpg
SOFT={'tour:52','tour:58','tour:416','tour:512','tour:722','tour:740','tour:1886','tour:392'}                       # moving camera: 2-10 cm in the film is too low
WANT=['HERRINGBONE','DECKBRICK','HEX','SLAB','JURA','GRANITE','ASPHBLOCK','BLUESTONE']
A=[json.load(open(p+'/stats.json')) for p in sys.argv[1:]]
for m in WANT:
    rows=[t for t in A[0] if t[1]==m and t[0] not in BAD]
    if not rows: continue
    print(m); K=[]
    for t in rows:
        o=[next((x for x in a if x[0]==t[0] and x[1]==m),None) for a in A]
        f=np.array(t[3])*100; g=[np.array(x[5])*100 if x else f*np.nan for x in o]; soft=t[0] in SOFT; K.append((soft,f,g))
        print('  %-10s%s'%(t[0],'~' if soft else ' '),' L',' '.join('%5.1f|'%f[i]+'/'.join('%.1f'%q[i] for q in g) for i in range(3)),'  R/G',' '.join('%4.1f|'%f[i]+'/'.join('%.1f'%q[i] for q in g) for i in range(3,6)))
    md=lambda i,h:np.nanmedian([h(k)[i] for k in K if not (k[0] and i%3==0)] or [np.nan])
    print('  median      L',' '.join('%5.1f|'%md(i,lambda k:k[1])+'/'.join('%.1f'%md(i,lambda k:k[2][n]) for n in range(len(A))) for i in range(3)),'  R/G',' '.join('%4.1f|'%md(i,lambda k:k[1])+'/'.join('%.1f'%md(i,lambda k:k[2][n]) for n in range(len(A))) for i in range(3,6)))
