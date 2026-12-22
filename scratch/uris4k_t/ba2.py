import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/uris4k_t'); from ob import *
from scipy.optimize import least_squares
V=['tour:372','tour:374','tour:380','tour:382','drone2:312','drone2:314','drone2:316','tour:384','tour:378']
V=[q for q in V if film.view(q)[1] in film.poses(film.view(q)[0])]
OVR0=json.load(open(D+'cams.json')); OVR.clear(); FY=69.55; R=(-25.5,25.5,47.5,62.6); ppm=40
G={}
for q in V: o=ortho(q,'y',FY,*R,ppm,grid=0); g=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype(np.float32); m=(np.abs(o.astype(int)-60).sum(-1)>3).astype(np.uint8); m=cv2.erode(m,np.ones((9,9),np.uint8)); G[q]=(cv2.GaussianBlur(g,(0,0),1.2),m)
ref='drone2:312' if len(sys.argv)<2 else sys.argv[1]
pts=[]; obs=[]
h=26; s=34
for refq in ['drone2:312','tour:372','tour:380']:
    g,m=G[refq]; H,W=g.shape
    for y in range(h+s,H-h-s,40):
        for x in range(h+s,W-h-s,40):
            t=g[y-h:y+h,x-h:x+h]
            if not m[y-h:y+h,x-h:x+h].all() or t.std()<9: continue
            gx=cv2.Sobel(t,cv2.CV_32F,1,0); gy=cv2.Sobel(t,cv2.CV_32F,0,1); A=np.array([[ (gx*gx).mean(),(gx*gy).mean()],[(gx*gy).mean(),(gy*gy).mean()]]); 
            if np.linalg.eigvalsh(A)[0]<60: continue
            L=[(refq,x,y)]
            for q in V:
                if q==refq: continue
                g2,m2=G[q]; w=g2[y-h-s:y+h+s,x-h-s:x+h+s]
                if not m2[y-h-s:y+h+s,x-h-s:x+h+s].all(): continue
                r=cv2.matchTemplate(w,t,cv2.TM_CCOEFF_NORMED); _,mx,_,p=cv2.minMaxLoc(r)
                if mx<.80 or p[0] in(0,2*s) or p[1] in(0,2*s): continue
                a=r[p[1],p[0]-1:p[0]+2]; b=r[p[1]-1:p[1]+2,p[0]]; dx=(a[0]-a[2])/(2*(a[0]+a[2]-2*a[1])+1e-9); dy=(b[0]-b[2])/(2*(b[0]+b[2]-2*b[1])+1e-9)
                L.append((q,x+p[0]-s+dx,y+p[1]-s+dy))
            if len(L)>1:
                k=len(pts); pts.append((R[0]+x/ppm,R[3]-y/ppm))
                for q,u,w2 in L:
                    P=[R[0]+u/ppm,FY,R[3]-w2/ppm]; uv,_=proj(P,cam(q)); obs.append((V.index(q),k,uv[0,0],uv[0,1]))
from collections import Counter
print(len(pts),len(obs),Counter(V[o[0]] for o in obs))
C0=np.array([film.cam(*film.view(q)) for q in V],float)
# anchors: known 3D (layout symmetric about XC, tower from lidar) with pixels
XC=.05; A=[]; 
def an(q,X,uv,w=1.): A.append((V.index(q),X,uv,w))
for q,P,uv in (('tour:380',(-24.8,84.6,85.62),(999,510)),('tour:380',(25,84.6,85.62),(2781,320)),('tour:372',(-24.8,84.6,85.62),(1624,209)),('tour:374',(-24.8,84.6,85.62),(2164,114)),('tour:382',(-24.8,84.6,85.62),(2337,81))): an(q,P,uv,3.)
R380={-22.1:(-22.2,-19.32),-16.3:(-16.57,-13.57),-10.38:(-10.73,-7.6),7.38:(7.17,10.2),13.3:(13.0,16.07),19.1:(18.87,21.8)}; R312={-22.1:(-22.4,-19.38),-16.3:(-16.57,-13.52),-10.38:(-10.67,-7.57),7.38:(7.1,10.1),13.3:(13.0,16.03)}
for q,R_ in (('tour:380',R380),('drone2:312',R312)):
    o=OVR0[q]
    for a,(l,r) in R_.items():
        for (z3,zr) in (((60.18,60.23 if 'tour' in q else 60.12),(57.05,57.13 if 'tour' in q else 57.05),(56.48,56.55 if 'tour' in q else 56.4),(53.33,53.42 if 'tour' in q else 53.3)) ):
            for xr,xt in ((l,a),(r,a+3.0)): 
                uv_,_=proj([[xr+.33,FY,zr]],o); an(q,(xt+XC,FY,z3),uv_[0],1.)
for (q,x3,z3,xr,zr) in (('tour:380',-24.6,62.13,-24.9,62.28),('tour:380',24.7,62.13,24.4,62.17),('drone2:312',-24.6,62.13,-24.9,62.03),('tour:380',24.7,47.75,24.4,48.0),('tour:380',5.5,47.75,5.2,47.72),('drone2:312',-24.6,47.75,-24.9,47.63),('drone2:312',5.5,47.75,5.3,47.6)): uv_,_=proj([[xr+.33,FY,zr]],OVR0[q]); an(q,(x3,FY,z3),uv_[0],2.); O=np.array(obs); ci=O[:,0].astype(int); pi=O[:,1].astype(int); uv=O[:,2:]
P0=np.array(pts)
def unpack(z): return C0[:,[0,1,2,3,4,6]]+z[:len(V)*6].reshape(-1,6)*np.array([1,1,.3,1,.5,.5]), z[len(V)*6:].reshape(-1,2)
def res(z):
    c,p=unpack(z); r=[]
    for k in range(len(V)):
        m=ci==k; X=np.stack([p[pi[m],0],np.full(m.sum(),FY),p[pi[m],1]],1); cc=[*c[k,:5],C0[k,5],c[k,5]]; q,_=proj(X,cc); r.append(((q-uv[m])/3).ravel())
    for (k,X,uv_,w) in A: q,_=proj([X],[*c[k,:5],C0[k,5],c[k,5]]); r.append(((q[0]-uv_)/3*w))
    return np.concatenate(r+[z[:len(V)*6]*1])
from scipy.sparse import lil_matrix
n=len(V)*6; S=lil_matrix((len(O)*2+len(A)*2+n,n+len(pts)*2),dtype=int); r0=0
for k in range(len(V)):
    m=np.where(ci==k)[0]
    for i in m: S[r0:r0+2,k*6:k*6+6]=1; S[r0:r0+2,n+2*pi[i]:n+2*pi[i]+2]=1; r0+=2
for (k,X,uv_,w) in A: S[r0:r0+2,k*6:k*6+6]=1; r0+=2
for j in range(n): S[r0+j,j]=1
z=np.concatenate([np.zeros(n),P0.ravel()]); s0=least_squares(res,z,jac_sparsity=S,loss='soft_l1',x_scale='jac',max_nfev=40)
c,p=unpack(s0.x); rr=res(s0.x)[:-n].reshape(-1,2)*3; r=rr[:len(O)]; ra=rr[len(O):]
for (k,X,uv_,w),e in zip(A,ra): print(V[k],np.round(X,2),np.round(e/w,1))
print('px rms',np.median(np.linalg.norm(r,axis=1)))
D2={}
for k,q in enumerate(V):
    print(q,'moved',np.round(c[k]-C0[k,[0,1,2,3,4,6]],2)); D2[q]=[*map(float,c[k,:5]),float(C0[k,5]),float(c[k,5])]
OVR.update(D2); json.dump(OVR,open(D+'cams.json','w'),indent=0)
