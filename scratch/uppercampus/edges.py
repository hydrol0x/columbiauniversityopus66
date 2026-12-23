import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/uppercampus')
from bl import B
for bn in map(int,A):
    for q in B:
        if q['bin']!=bn or not(-125<q['cx']<125 and 60<q['cy']<215): continue
        V={}
        for t,P in q['S']:
            if t!='W': continue
            for i in range(len(P)):
                a,b=P[i],P[(i+1)%len(P)]
                if abs(a[0]-b[0])<.02 and abs(a[1]-b[1])<.02 and abs(a[2]-b[2])>.5:
                    k=(round(a[0],1),round(a[1],1)); lo,hi=min(a[2],b[2]),max(a[2],b[2]); V.setdefault(k,set()).add((round(lo,1),round(hi,1)))
        print('==',bn,q['nm'],len(V)); print('; '.join(f"{k[0]},{k[1]}: "+' '.join(f'{a}-{b}' for a,b in sorted(v)) for k,v in sorted(V.items()) if max(b-a for a,b in v)>2.5))
