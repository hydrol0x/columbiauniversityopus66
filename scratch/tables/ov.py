# overlay of the parametric table on the film
from fit import *
import cv2,sys
S3=dict(R=.457,H=.78,ro=.965,ri=.075,a=math.radians(30),so=1.02,si=.60,hs=.445,b=.53)
def pts(p):
    pol=lambda r,t,z:(r*math.cos(t),r*math.sin(t),z); L=[]
    c=[2*math.pi*i/60 for i in range(61)]; L.append([pol(p['R'],t,p['H']) for t in c]); L.append([pol(p['R'],t,p['H']-.045) for t in c]); L.append([pol(.022,t,p['H']) for t in c])
    for k in range(3):
        A=k*2*math.pi/3
        for s in (-1,1):
            t=A+s*p['a']; L.append([pol(p['ri'],t,.004),pol(p['ro'],t,.004)])
            q=path(p); L.append([pol(r,t,z) for r,z in q])
        n=13
        for i in range(n):
            t=A-p['b']+2*p['b']*i/(n-1); L.append([pol(r,t,z) for r,z in ((p['si'],p['hs']),(p['so'],p['hs']),(p['so'],p['hs']-.064),(p['si'],p['hs']-.064),(p['si'],p['hs']))])
        for r in ('si','so'): L.append([pol(p[r],A-p['b']+2*p['b']*i/20,p['hs']) for i in range(21)])
    return L
def fil(P,R,n=7):
    o=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        a,b,c=map(np.array,(a,b,c)); u=(a-b)/np.linalg.norm(a-b); v_=(c-b)/np.linalg.norm(c-b); th=math.acos(np.clip(u@v_,-1,1)); r=R[len(R)-1 if len(o)>1 else 0]; t=r/math.tan(th/2); ctr=b+(u+v_)/np.linalg.norm(u+v_)*r/math.sin(th/2); p0,p1=b+u*t,b+v_*t; a0=math.atan2(*(p0-ctr)[::-1]); a1=math.atan2(*(p1-ctr)[::-1]); d=(a1-a0+math.pi)%(2*math.pi)-math.pi; o+=[tuple(ctr+r*np.array([math.cos(a0+d*i/n),math.sin(a0+d*i/n)])) for i in range(n+1)]
    return o+[P[-1]]
def path(p): return fil(p.get('path',[(.76,.30),(1.10,.038),(.112,.038),(.112,.74)]),p.get('rad',[.085,.11]))
def fitpose(q,p,x0,free=4):
    ob=O[q][4]
    def rs(x):
        pol=lambda r,t,h:(x[0]+r*math.cos(t),x[1]+r*math.sin(t),x[2]+h); r=[]
        for o in ob:
            k=o[0]
            if k in 'LR': uv=PR(q,[pol(p['R'],w,p['H']-.015) for w in np.linspace(0,6.2,60)])[:,0]; r.append(((uv.min() if k=='L' else uv.max())-o[1])/4)
            elif k=='hole': r+=list((PR(q,[pol(0,0,p['H'])])[0]-o[1:3])/4)
            elif k in('out',): r+=list((PR(q,[pol(p['ro'],x[3]+o[1]*2*np.pi/3+o[2]*p['a'],.004)])[0]-o[3:5])/4)
        return np.array(r)
    return least_squares(rs,x0,loss='soft_l1')
def PR(q,X): F.lens('tour'); f,s=q.split(':'); return v.project(np.atleast_2d(np.array(X,float)),F.cam(f,s))[0]
X0={'tour:648':(35.708,175.812,46.285,62.),'tour:600':(35.181,184.02,46.218,79.1),'tour:552':(-11.378,154.116,47.291,53.7),'tour:1392':(83.379,-157.041,39.604,119.7)}
def draw(q,p,out,W=900,ctr=None):
    # the yaw is known modulo 120 up to the numbering of the seats
    F.size(3840,2160); best=min((fitpose(q,p,[*X0[q][:3],math.radians(X0[q][3]+120*k)]) for k in range(3)),key=lambda m:m.cost); x=best.x; print(q,np.round(x[:3],3),round(math.degrees(x[3])%120,1),'cost',round(best.cost,2))
    f,s=F.view(q); u=F.film(f,s); L=pts(p); al=[]; k=3
    for l in L:
        w=[(x[0]+a*math.cos(x[3])-b*math.sin(x[3]),x[1]+a*math.sin(x[3])+b*math.cos(x[3]),x[2]+c) for a,b,c in l]; al.append(PR(q,w))
    c=np.concatenate(al).mean(0) if ctr is None else ctr; x0,y0=int(c[0]-W/2),int(c[1]-W*.4); x0=max(0,x0); im=cv2.resize(u[y0:y0+int(W*.75),x0:x0+W],None,fx=k*.7,fy=k*.7,interpolation=cv2.INTER_CUBIC); im2=im.copy()
    for a in al: cv2.polylines(im2,[np.int32((a-[x0,y0])*k*.7*8)],False,(0,255,255),1,cv2.LINE_AA,3)
    cv2.imwrite(out,im2,[1,92])
if __name__=='__main__':
    ims=[]
    for q in X0: draw(q,S3,'ov_%s.jpg'%q.split(':')[1]); i=cv2.imread('ov_%s.jpg'%q.split(':')[1]); ims.append(cv2.resize(i,(950,int(950*i.shape[0]/i.shape[1]))))
    h=min(i.shape[0] for i in ims); ims=[i[:h] for i in ims]; cv2.imwrite('ov.jpg',np.vstack([np.hstack(ims[:2]),np.hstack(ims[2:])]),[1,93])
