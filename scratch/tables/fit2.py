from fit import *
Q=list(O); G0={'tour:648':(35.8,175.6,46.28),'tour:600':(34.8,184.2,46.27),'tour:552':(-11.3,154.0,47.2),'tour:1392':(83.4,-157.0,39.6)}
C={}
for q in Q: f,s=F.view(q); C[q]=F.cam(f,s)
F.size(3840,2160)
def P(q,X): F.lens('tour'); return v.project(np.atleast_2d(np.array(X,float)),C[q])[0]
def res(p,full=False):
    R,H,ro,ri,a,so,si,hs,b=p[:9]; r=[]; lab=[]
    for i,q in enumerate(Q):
        x,y,z,t=p[9+4*i:13+4*i]; pol=lambda r_,th,h:(x+r_*math.cos(th),y+r_*math.sin(th),z+h)
        for o in O[q][4]:
            k=o[0]
            if k in 'LR':
                th=np.linspace(0,2*np.pi,73)[:-1]; uv=P(q,[pol(R,w,H-.012) for w in th])[:,0]; e=[((uv.min() if k=='L' else uv.max())-o[1])/4]
            elif k=='hole': e=list((P(q,[(x,y,z+H)])[0]-o[1:3])/4)
            else:
                th=t+o[1]*2*np.pi/3+o[2]*(a if k in('out','in') else b); rr,h={'out':(ro,.006),'in':(ri,.006),'so':(so,hs),'si':(si,hs)}[k]; sg={'out':4,'in':6,'so':6,'si':6}[k]; e=list((P(q,[pol(rr,th,h)])[0]-o[3:5])/sg)
            r+=e; lab+=[(q,)+tuple(o[:3])]*len(e)
        r.append((z-G0[q][2])/.04); lab.append((q,'z'))
    r+=[(R-.4572)/.03,(H-.75)/.04]; lab+=['pR','pH']
    return (np.array(r),lab) if full else np.array(r)
best=None
p0=[.457,.75,1.02,.17,.5,1.0,.68,.45,.45]
import itertools
# find each yaw alone by grid
ys=[]
for i,q in enumerate(Q):
    bb=None
    for t in np.radians(range(0,360,15)):
        def rs(z,q=q): 
            global Q; Q0=Q; Q=[q]; r=res(np.r_[p0,z]); Q=Q0; return r
        m=least_squares(rs,[*G0[q],t],loss='soft_l1'); 
        if bb is None or m.cost<bb[0]: bb=(m.cost,m.x)
    print(q,bb); ys+=list(bb[1])
m=least_squares(res,np.r_[p0,ys],loss='soft_l1')
p=m.x; print(m.cost); print(dict(zip('R H ro ri a so si hs b'.split(),np.round(p[:9],3))),'a deg',math.degrees(p[4]),'b',math.degrees(p[8]))
for i,q in enumerate(Q): print(q,np.round(p[9+4*i:12+4*i],3),round(math.degrees(p[12+4*i])%120,1))
r,l=res(p,True)
for a,b in zip(r,l): 
    if abs(a)>1.5: print(b,round(a,1))
