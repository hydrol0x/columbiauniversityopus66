# pk2.py "view U1 V1 U2 V2 h L" : two ends of an edge of length L at height h; along-ground solution, and the one scaled about the camera so that the length is right
import sys
from gp import *
from tmark import gz2
for a in sys.argv[1:]:
    q,*r=a.split(); U1,V1,U2,V2,h,L=map(float,r); f,s=F.view(q); c=np.array(F.cam(f,s)[:3],float)
    p=np.array(at(q,U1,V1,h)); r_=np.array(pl(q,U2,V2,p[2])); l=np.linalg.norm(p-r_); k=L/l; P,Q=c+(p-c)*k,c+(r_-c)*k; m=(P+Q)/2
    print(q,'ground %.2f len %.2f'%(p[2]-h,l),np.round(p[:2],2),np.round(r_[:2],2),'| scaled',np.round(P[:2],2),np.round(Q[:2],2),'mid',np.round(m[:2],2),'ang %.1f'%math.degrees(math.atan2(Q[1]-P[1],Q[0]-P[0])),'z %.2f'%(P[2]-h))
