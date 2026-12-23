# pixels (4K) of a film view onto the roof slope of a hall: x0,x1 eaves in x, eave height, pitch
import sys,json; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F, numpy as np
OVER=json.load(open(S+'avcourt/over.json')); q=sys.argv[1]; f,s=F.view(q); F.size(3840,2160); c=OVER.get(q) or F.cam(f,s); side=sys.argv[2]; pts=[tuple(map(float,a.split(','))) for a in sys.argv[3:]]
E=72.6+.92 if side=='E' else 55.5-.92
def P(d,y): return np.array([[ (72.6+.92-d) if side=='E' else (55.5-.92+d), y, 67.38+4.65*d/(8.2+.92) ]])
for u in pts:
    A=np.array([4.,40.]); g=lambda A:F.v.project(P(*A),c)[0][0]-u
    for _ in range(20):
        r=g(A); J=np.stack([(g(A+d)-r)/1e-3 for d in np.eye(2)*1e-3],1); A=A-np.linalg.solve(J,r)
    print(u,'d from eave %.2f  y %.2f  x %.2f'%(A[0],A[1],P(*A)[0,0]))
