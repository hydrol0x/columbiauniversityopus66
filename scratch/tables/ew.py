# ew.py "view U1 V1 U2 V2 L [dirdeg]" : an edge of known length L and known direction (0 = along X, 90 = along Y): where it stands (bearings only)
import sys
from gp import *
for a in sys.argv[1:]:
    q,*r=a.split(); r=list(map(float,r)); U1,V1,U2,V2,L=r[:5]; g=math.radians(r[5] if len(r)>5 else 0); f,s=F.view(q); c=np.array(F.cam(f,s)[:3],float)
    d1=np.array(ray(q,U1,V1)[1]); d2=np.array(ray(q,U2,V2)[1]); u=np.array([math.cos(g),math.sin(g)])
    A=np.array([[d2[0],-d1[0]],[d2[1],-d1[1]]]); t=np.linalg.solve(A,u*L)
    if t[0]<0: t=np.linalg.solve(A,-u*L)
    P,Q=c+d1*t[1],c+d2*t[0]; print(q,np.round(P,2),np.round(Q,2),'mid',np.round((P+Q)/2,2),'dist %.1f'%np.linalg.norm((P+Q)/2-c))
