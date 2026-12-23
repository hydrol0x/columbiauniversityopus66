# mk.py film:sec...: writes shots.txt from solved film cameras
import sys; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path.insert(0,S); sys.argv0=sys.argv[1:]; import film as F
out=[]
for q in sys.argv0:
    f,s=F.view(q); P=F.poses(f)
    if s not in P: k=min(P,key=lambda k:abs(int(k)-int(s))); print(q,'->',k); s=k
    c=P[s]; out.append((f'{f}_{int(s):04d}',F.preset(f,s),c))
print(out[0]); import json; json.dump([(n,p,c) for n,p,c in out],open(S+'/truth/cams.json','w'))
import math
with open(S+'/truth/shots.txt','w') as f:
    for n,p,c in out: p='overcast'; f.write('%s %s %.3f %.3f %.3f %.3f %.3f %.2f %.3f\n'%(n,p,*c[:6],c[6]))
