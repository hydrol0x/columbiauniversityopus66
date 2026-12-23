import math,collections
L=collections.Counter(); ex=collections.defaultdict(list); n=0
for l in open('/tmp/claude-0/s/948675706019/scratchpad/softedge/dbl.txt'):
    if len(l.split())!=10: continue
    _,s,a,b,x0,y0,x1,y1,dz,z=l.split(); n+=1; d=math.dist((float(x0),float(y0)),(float(x1),float(y1))); k=(int(s),)+((int(a),int(b)) if float(dz)<0 else (int(b),int(a))); L[k]+=d; ex[k].append((round(d,2),x0,y0,x1,y1,dz,z))
print(n,'steps')
for k,v in L.most_common(18): print('soft upper' if k[0] else 'hard upper',k[1:],round(v,1),'m',max(ex[k]))
print('soft total', round(sum(v for k,v in L.items() if k[0]),1), 'm')
for k,v in L.most_common():
    if k[0]: print(k[1:],round(v,1),'m',sorted(ex[k])[-2:])
