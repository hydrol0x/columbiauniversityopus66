import numpy as np,cv2
P,T=.083,.30; L=[]
def vol(c,r,a0,dr,fr,bend,turns=1.35):
    c,fr,bend=map(np.array,(c,fr,bend)); q=c+r*np.array([np.cos(a0),np.sin(a0)]); l=[fr*(1-t)**2+bend*2*t*(1-t)+q*t*t for t in np.linspace(0,1,9)]
    for k in range(1,27): t=k/26; a=a0+dr*t*2*turns*np.pi; l.append(c+r*(1-.80*t)*np.array([np.cos(a),np.sin(a)]))
    L.append(l)
pi=np.pi
vol((.050,.243),.021,pi*.95,-1,(-.030,.120),(.026,.185))
vol((.020,.150),.021,pi*.05,1,(.072,.232),(.044,.200))
vol((.058,.062),.019,pi*.95,-1,(-.004,-.010),(.034,.025))
L.append([np.array(p) for p in ((.0,.108),(.006,.090),(.018,.078),(.030,.074))]); L.append([np.array(p) for p in ((.078,.045),(.084,.022),(.082,.0))])
nu,nv=64,232; ys,xs=np.mgrid[0:nv,0:nu]; p=np.stack([xs*P/nu,ys*T/(nv-1)],-1); H=np.zeros((nv,nu))
for l in L:
    for s in (-1,0,1):
        d=np.full((nv,nu),9.)
        for a,b in zip(l[:-1],l[1:]):
            a=a+np.array([P*s,0]); b=b+np.array([P*s,0]); e=b-a; t=np.clip(((p-a)@e)/max(1e-12,e@e),0,1); d=np.minimum(d,np.linalg.norm(p-a-t[...,None]*e,axis=-1))
        H=np.maximum(H,np.sqrt(np.clip(1-(d/.0050)**2,0,1)))
g=np.tile(H[::-1],(1,5)); gy,gx=np.gradient(g*3); im=np.clip(120+gx*-40+gy*60+g*40,0,255).astype(np.uint8); cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/plaza/f1.jpg',cv2.resize(im,None,fx=3,fy=3))
