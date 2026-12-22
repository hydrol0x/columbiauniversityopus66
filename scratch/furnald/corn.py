import cv2,numpy as np,math
exec(open('recam.py').read().split('sl=0')[0])
from und import und
L={}
for l in open('allL.txt'):
    q=l.split()
    if q[0].startswith('f'): v=[float(x) for x in q[2:]]; L[q[0][1:]]=[v[0],v[1],v[2],v[3],v[4],v[6]]
ims=[]
for s,(x,ya,yb,off) in {'1938':(-99.05,-156.6,-144.9,0),'1940':(-99.05,-156.6,-144.9,0),'1934':(-99.05,-156.6,-144.9,0),'2014':(-99.10,-186.6,-175,0),'1914':(-99.05,-156.6,-144.9,0),'2016':(-99.1,-186.6,-175,0)}.items():
    c=L[s]
    def P(o,z): 
        R=pj(c,np.array([[x+o,y,z] for y in np.linspace(ya-o,yb+o,40)])); return R[0][R[1]>.5]
    q=P(.3,46.0); q=q[(q[:,0]>0)&(q[:,0]<640)&(q[:,1]>0)&(q[:,1]<360)]
    if len(q)<2: print(s,'off'); continue
    m=q[len(q)//2]; x0=int(min(max(m[0]-50,0),540)); y0=int(min(max(m[1]-30,0),300)); Z=8
    und(int(s),x0,y0,x0+100,y0+60,Z,0,'u/_c.jpg'); a=cv2.imread('u/_c.jpg'); b=a.copy()
    for o,z,col in ((0.18,45.62,(0,255,0)),(.73,46.33,(0,0,255)),(.65,46.10,(255,255,0)),(.30,46.75,(255,0,255))):
        r=((P(o,z)-[x0,y0])*Z).astype(int); cv2.polylines(b,[r.reshape(-1,1,2)],False,col,1)
    cv2.putText(b,s,(5,20),0,.7,(0,255,255),2); ims.append(np.hstack([a,b]))
cv2.imwrite('u/corn.jpg',np.vstack(ims))
