import re,collections
o=[]
for l in open('assets/world/caps.txt'):
    v=re.findall(r'-?\d+\.?\d*',l)
    if len(v)>=5:
        a=[float(q) for q in v[:5]]
        if 146<a[0]<395 and -583<a[1]<-386: o.append(a)
d=collections.defaultdict(lambda:[0,0.,99,0])
for a in o: k=(int(a[0]//6)*6,int(a[1]//6)*6); e=d[k]; e[0]+=1; e[1]+=(a[2]-a[0])*(a[3]-a[1]); e[2]=min(e[2],a[4]); e[3]=max(e[3],a[4])
print(len(o),'lids','%.0f m2'%sum((a[2]-a[0])*(a[3]-a[1]) for a in o))
for k,e in sorted(d.items(),key=lambda q:-q[1][1])[:26]: print(k,e[0],'%.1f m2 z %.1f..%.1f'%tuple(e[1:]))
