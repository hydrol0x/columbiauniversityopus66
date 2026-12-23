import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/plaza'); import tr, numpy as np, film as F, video_match as v
from scipy.optimize import least_squares
f,s=F.view('feb21:344'); F.size(3840,2160); c=F.cam(f,s); B=v.basis(c[3],c[4],c[6]); fo=v.focal(c[5]); print('cam',np.round(c,3))
def pr(p): d=(np.asarray(p,float)-np.array(c[:3]))@np.linalg.inv(B); return np.array([v.W/2+fo*d[0]/d[2],v.H/2+fo*d[1]/d[2]])
for q,n in (((-41.5,-46.3),'west'),((41.5,-46.4),'east')): print(n,np.round(pr((*q,45.0)),0),'dist',round(np.hypot(q[0]-c[0],q[1]-c[1]),2))
P2=lambda u,v_:np.array([1310+u/3,1300+v_/3]); P1=lambda u,v_:np.array([1330+u/3,970+v_/3])
bt=[P2(*q) for q in ((88,68),(440,64),(1003,55),(1408,48))]; bb=[P2(*q) for q in ((92,248),(440,255),(1005,237),(1412,222))]; dt=[P2(*q) for q in ((45,262),(420,264),(1022,252),(1460,228))]
def corners(x,y,a,th,z): R=a/np.cos(np.pi/8); return [np.array([x+R*np.cos(th+t),y+R*np.sin(th+t),z]) for t in np.radians([-67.5,-22.5,22.5,67.5])]
def res(p,full=False):
    y,th,a1,a2,zt,zb,x=p; r=[]
    for C,Q in ((corners(x,y,a1,th,zt),bt),(corners(x,y,a1,th,zb),bb),(corners(x,y,a2,th,zb),dt)):
        for A,q in zip(C,Q): r+=list(pr(A)-q)
    r.append((x+41.5)*30); return np.array(r)
best=None
for th0 in (-.3,0,.3):
    for mir in (0,):
        s_=least_squares(res,[-46.3,th0,.85,.9,44.6,44.35,-41.5]); 
        if best is None or s_.cost<best.cost: best=s_
print('fit y th a_block a_die zt zb x',np.round(best.x,3),'rms px',np.round(np.sqrt(np.mean(best.fun**2)),2)); print(np.round(best.fun[:24].reshape(3,4,2),1).tolist())
y,th,a1,a2,zt,zb,x=best.x
# bronze profile: silhouette half width at image rows -> radius and height on the plane through the axis facing the camera
prof=[('torus bottom',75+30,1320-30,1035),('torus widest',75,1322,955),('torus top',150,1200,880),('frill',158,1190,842),('neck low',330,1040,812),('neck mid',430,975,730),('neck top',445,962,690),('beads',388,1005,650),('egg top',400,985,580),('garland bottom',350,1040,575),('garland widest',282,1090,500),('garland top',340,1050,432),('cove low',370,1015,405),('cove mid',470,915,350),('cove top',478,905,310),('band',430,953,275),('leaf foot',440,948,240),('leaf mid',425,955,170),('leaf top',392,1000,125),('white ring',465,925,40),('white foot',495,892,85)]
def onplane(u,v_): # vertical plane through axis, normal to the view (horizontal part)
    q=P1(u,v_); d=np.array([(q[0]-v.W/2)/fo,(q[1]-v.H/2)/fo,1])@B; o=np.array(c[:3]); n=np.array([o[0]-x,o[1]-y,0]); n/=np.linalg.norm(n); t=np.dot(np.array([x,y,0])-np.array([o[0],o[1],0]),n)/np.dot(d,n); return o+d*t
D=np.hypot(c[0]-x,c[1]-y); print('dist',D)
for n,l,r,h in prof: A,C=onplane(l,h),onplane(r,h); w=np.linalg.norm((A-C)[:2])/2; w=D*np.sin(np.arctan(w/D)); print('%-15s r %.3f z %.3f'%(n,w,(A[2]+C[2])/2))
print('--- bench'); 
for a,z in ((1.47,46.81),(1.40,46.86),(1.36,46.37)): print(a,z,[np.round(pr(A)).astype(int).tolist() for A in corners(x,y,a,th,z)])
print('px/m front',fo/(D-.9))
