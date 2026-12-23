import sys; sys.path.insert(0,'.')
from ortho import *
from scipy.optimize import least_squares
XC=-.37;P=3.655;YF=-210.
def model(q):
    c=[*q[:5],55.5,q[5]]; ya,yc,yw,dx,rw,bw,sw=q[6:13]; r=[]
    def a(x,y,z,u,v,wu=1,wv=1):
        t=proj(c,np.array([[x,y,z]]))[0]; r.append(wu*(t[0]-u)); r.append(wv*(t[1]-v))
    for k,u0,u1,v0,v1 in ((2,391,473,325,325.5),(3,195,280,320.5,322.5),(4,9,90,312.5,316.5)):
        a(XC+k*P+bw,YF,45.75,u0,v0); a(XC+k*P-bw,YF,45.75,u1,v1)
    for k,(u,v) in enumerate(((455,296),(394,295.5),(332,294.5),(272,293),(213,291.5),(153,289.5),(96,287.5),(40,285.5))): a(6.17+dx+1.23*k,YF+.04,46.35,u,v,.7,.7)
    for u,v in ((60,243),(200,246.5),(300,248.5),(400,251.5),(500,254)): r.append((ony(c,u,v,YF)[1]-47.4)*40)
    for u,v in ((240,45.5),(330,47.5),(404,51.5),(480,55)): r.append((ony(c,u,v,ya)[1]-59.5)*30)
    for x,u,v in ((8.77,326,50),(12.42,247,46),(5.11,404,54),(1.46,481,57)): a(x,yc,59.35,u,v,1,0)
    for x,u,v in ((8.77,329,214),(12.42,184,210),(5.11,487,219)): a(x,yc,48.7,u,v,.6,0)
    for k,u0,u1,v in ((2,353,429.5,192.5),(3,230,308,190)): a(XC+k*P+1.18+rw,yw+.10,50.74,u0,v); a(XC+k*P-1.18-rw,yw+.10,50.74,u1,v)
    for k,u0,u1 in ((2,374,403),(3,253,282),(4,131,160.5)): a(XC+k*P+sw,yw,49.6,u0,0,1,0); a(XC+k*P-sw,yw,49.6,u1,0,1,0)
    r.append(rw*8); r.append((sw-.40)*10); r.append((yc-yw-.85)*6); r.append((ya+210)*4)
    return r
c0=json.load(open('c1748.json')); s=least_squares(model,[*c0[:5],c0[6],-210.1,-210.6,-211.4,0,0.0,.7,.4],loss='soft_l1'); q=s.x
print('pose',np.round(q[:6],3),'arch',q[6].round(2),'col',q[7].round(2),'wall',q[8].round(2),'swag dx',q[9].round(3),'rw',q[10].round(3),'base hw',q[11].round(3),'slot hw',q[12].round(3)); print(np.round(model(q),1))
c=[*q[:5],55.5,q[5]]; json.dump([float(v) for v in c],open('c1748.json','w'))
for n,u,v in (('ledge edge',400,221),('ledge edge',200,215),('corona bottom',400,240),('corona bottom',200,236)): print(n,[tuple(np.round(ony(c,u,v,y),2).tolist()) for y in (-209.4,-209.65,-210.)])
print('cornice lines',[(v,[round(ony(c,320,v,y)[1],2) for y in (-209.2,-210)]) for v in (2,8,18,28,34,39)])
print('win top (v 78 at u 290)',[round(ony(c,290,v,q[8])[1],2) for v in (75,80,85)],'slot bottom',ony(c,388,219,q[8]))
