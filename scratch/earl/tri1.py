from n1 import a,b
from hs import *
def meet(L):
    A=np.zeros((3,3));B=np.zeros(3);O=[]
    for c,u,v in L:
        d=ray(u,v,c); d/=np.linalg.norm(d); M=np.eye(3)-np.outer(d,d); o=np.array(c[:3]); A+=M; B+=M@o; O.append((o,d))
    p=np.linalg.solve(A,B); return np.round(p,2),[round(float(np.linalg.norm(np.cross(p-o,d))),2) for o,d in O]
print('bright E',meet([(a,94,262.8),(b,242,262.3)]))
for x in (-60,-64,-66): print(x,onx(94,262.8,a,x),onx(242,262.3,b,x))
for y in (5,9.5,11): print(y,ony(183.7,276.5,a,y))
