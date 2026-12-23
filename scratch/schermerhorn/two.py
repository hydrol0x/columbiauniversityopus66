from calA import A
from calB import Bc
from cal import *
def tri(a,b):
    (o,d),(p,e)=A.ray(*a),Bc.ray(*b); d=d/np.linalg.norm(d); e=e/np.linalg.norm(e); t=np.linalg.lstsq(np.stack([d,-e],1),p-o,rcond=None)[0]; x,y=o+d*t[0],p+e*t[1]; return (x+y)/2,np.linalg.norm(x-y)
def vert(ua,va,ub,vb):   # vertical line seen in both: plan position
    (o,d),(p,e)=A.ray(ua,va),Bc.ray(ub,vb); t=np.linalg.solve(np.stack([d[:2],-e[:2]],1),(p-o)[:2]); return (o+d*t[0])[:2].round(2),(o+d*t[0])[2].round(2),(p+e*t[1])[2].round(2)
