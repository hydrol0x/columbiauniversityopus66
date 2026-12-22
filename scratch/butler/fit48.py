import sys; sys.path.insert(0,'.')
from ortho import *
from scipy.optimize import least_squares
XC=-.37;P=3.655;YF=-210.
pts=[]
def a(x,z,u,v,y=YF,wu=1,wv=1): pts.append((x,y,z,u,v,wu,wv))
for k,u0,u1,v0,v1 in ((2,391,473,325,325.5),(3,195,280,320.5,322.5),(4,9,90,312.5,316.5)):
    a(XC+k*P+.76,45.75,u0,v0); a(XC+k*P-.76,45.75,u1,v1)
for k,(u,v) in enumerate(((455,296),(394,295.5),(332,294.5),(272,293),(213,291.5),(153,289.5),(96,287.5),(40,285.5))): a(6.17+1.23*k,46.35,u,v,YF-(-.04),.7,.7)
for u,v in ((60,243),(200,246.5),(300,248.5),(400,251.5),(500,254)): pts.append((None,YF,47.4,u,v,0,1))
def res(c):
    c=[*c[:5],55.5,c[5]]; r=[]
    for x,y,z,u,v,wu,wv in pts:
        if x is None: r.append(ony(c,u,v,y)[1]*40-z*40); continue
        q=proj(c,np.array([[x,y,z]]))[0]; r+=[wu*(q[0]-u),wv*(q[1]-v)]
    return r
c0=cam(1748); s=least_squares(res,[*c0[:5],c0[6]],loss='soft_l1'); c=[*s.x[:5],55.5,s.x[5]]
print('pose',np.round(c,3),'was',np.round(c0,3)); print('res',np.round(res(s.x),1))
# depth of the reading-room wall from known widths
W1=[(2,353,429.5,192.5,'win'),(3,230,308,190,'win'),(2,374,403,217,'slot'),(3,253,282,213,'slot'),(4,131,160.5,210,'slot')]
for k,u0,u1,v,n in W1:
    hw=1.18 if n=='win' else .43
    f=lambda y:[(ony(c,u0,v,y[0])[0]-ony(c,u1,v,y[0])[0])-2*hw]
    y=least_squares(f,[-211.5]).x[0]; print(n,k,'y by width %.2f'%y,'centre err at y=-211.2,-211.6,-211.95:',[round((ony(c,u0,v,q)[0]+ony(c,u1,v,q)[0])/2-XC-k*P,2) for q in (-211.2,-211.6,-211.95)],'z there',[round(ony(c,(u0+u1)/2,v,q)[1],2) for q in (-211.2,-211.6,-211.95)])
for n,u,v in (('ledge top edge',400,221),('ledge top edge',200,215),('corona bottom',400,240),('corona bottom',200,236),('plinth bottom?',480,220.5),('plinth base',330,216)): print(n,[tuple(np.round(ony(c,u,v,y),2)) for y in (-209.5,-209.75,-210.)])
json.dump([float(v) for v in c],open('c1748.json','w'))
