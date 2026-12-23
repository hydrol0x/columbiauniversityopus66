import sys,json,cv2,numpy as np
exec(open('shots.py').read().split("A=[]")[0]) if False else None
sys.path.insert(0,'..'); 
from curl0 import basis
src=open('shots.py').read().split('\n'); 
import re
for l in src[1:8]:
    if 'eng' in l or 'sys.argv' in l: continue
    try: exec(l)
    except Exception as e: print('skip',l[:80],e)
P0=json.load(open('../poses_pool.json')); XC=-.145
F=180/np.tan(np.radians(55.5/2))
def pr(c,X): v=(np.asarray(X,float)-c[:3])@basis(c[3],c[4],c[6]).T; return v[:,:2]/v[:,2:]*F+[320,180],v[:,2]
def draw(im,c,yA,zb,hb,y1,t,col):
    s=.664
    for hx,hy,z0,z1 in hb:
        C=[(XC+sx*hx*s,yA+sy*hy*s,zb+z) for z in (z0,z1) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))]; p,d=pr(c,C)
        for a,b in [(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]:
            if d[a]>.2 and d[b]>.2: cv2.line(im,tuple(int(v*2) for v in p[a]),tuple(int(v*2) for v in p[b]),col,1,16)
    for k in range(9):
        for xx in ((-20,-3),(3,19)):
            a=[(x,y1+k*t,zb+(k+1)*.142) for x in np.linspace(*xx,30)]; p,d=pr(c,a)
            for i in range(29):
                if d[i]>.3 and d[i+1]>.3: cv2.line(im,tuple(int(v*2) for v in p[i]),tuple(int(v*2) for v in p[i+1]),col,1,16)
O=[(2.25,1.80,0,.4515),(1.52,1.40,.4515,1.208),(1.37,1.20,1.208,1.54)]; N=[(2.25,1.80,0,.465),(1.52,1.40,.465,1.368),(1.37,1.20,1.368,1.673)]
A=[]
for s in ('254','264'):
    c=P0[s]; u=v.undistort(film(int(s)),c[5],v.K1); u=cv2.resize(u,(1280,720)); a,b=u.copy(),u.copy(); draw(a,c,-53.4,45.24,O,-54.35,.68,(0,0,255)); draw(b,c,-52.1,45.24,N,-53.1,.541,(0,255,0)); A.append(np.hstack([a,b]))
cv2.imwrite('al4.jpg',np.vstack(A))
