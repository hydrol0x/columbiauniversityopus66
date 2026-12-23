from cal import *
from scipy.optimize import least_squares
yk=lambda k:-25.28-1.2314*k
t5=lambda a,b:(2550+a/1.3178,b/1.3178); t7=lambda a,b:(2700+a/1.4035,b/1.4035)
# feet: front-N and front-S corners.  1092: k=0..; 1088: k from the refit
hw=.085
def F(k,s): return (161.9,yk(k)+s*hw)
obs={'tour:1092':[(0,-1,*t5(225,765)),(0,1,*t5(270,752)),(1,-1,*t5(585,655)),(1,1,*t5(640,635)),(2,-1,*t5(1028,520)),(2,1,*t5(1092,505)),(3,-1,*t5(1562,365)),(3,1,*t5(1635,342))],
 'tour:1088':[(3,-1,*t7(372,970)),(3,1,*t7(412,958)),(4,-1,*t7(680,885)),(4,1,*t7(730,868)),(5,-1,*t7(1050,772)),(5,1,*t7(1105,757)),(6,-1,*t7(1500,647)),(6,1,*t7(1565,627))]}
for off in (-1,0,1):
  for v,o in obs.items():
    if v=='tour:1092' and off: continue
    c0=np.array(cam(v)); l=LENS['tour']
    def res(p):
        c=c0.copy(); c[0]+=p[0]; c[1]+=p[1]; c[3]+=p[2]; c[4]+=p[3]; c[6]+=p[4]
        P=[(*F(k+off,s),p[5]) for k,s,_,_ in o]; u,_=proj(P,c,l[1],l[2]); return np.concatenate([(u-np.array([q[2:] for q in o])).ravel()/3,[p[0]/.4,p[1]/.4,p[2]/.4,p[3]/.4,p[4]/.3]])
    b=least_squares(res,[0,0,0,0,0,53]); print(off,v,np.round(b.x,2),'cost',round(b.cost,2),np.round(res(b.x)[:16]*3).astype(int))
print('--- free half width + fin line x')
for v,o in obs.items():
    c0=np.array(cam(v)); l=LENS['tour']
    def res(p,full=0):
        c=c0.copy(); c[0]+=p[0]; c[1]+=p[1]; c[3]+=p[2]; c[4]+=p[3]; c[6]+=p[4]
        P=[(161.9,yk(k)+s*p[6],p[5]) for k,s,_,_ in o]; u,_=proj(P,c,l[1],l[2]); r=(u-np.array([q[2:] for q in o])).ravel()
        return r if full else np.concatenate([r/3,[p[0]/.4,p[1]/.4,p[2]/.4,p[3]/.4,p[4]/.3]])
    for sg in (1,-1):
        b=least_squares(res,[0,0,0,0,0,53,.1*sg]); print(v,np.round(b.x,2),'cost',round(b.cost,2),np.round(res(b.x,1)).astype(int))
