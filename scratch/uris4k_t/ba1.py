import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/uris4k'); from ob import *
from scipy.optimize import least_squares
V=['tour:372','tour:374','tour:380','tour:382','drone2:312','drone2:314','drone2:316','tour:384','tour:378']
V=[q for q in V if film.view(q)[1] in film.poses(film.view(q)[0])]
FY=69.55; R=(-25.5,25.5,47.5,62.6); ppm=40
G={}
for q in V: o=ortho(q,'y',FY,*R,ppm,grid=0); g=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype(np.float32); m=(np.abs(o.astype(int)-60).sum(-1)>3).astype(np.uint8); m=cv2.erode(m,np.ones((9,9),np.uint8)); G[q]=(cv2.GaussianBlur(g,(0,0),1.2),m)
ref='drone2:312' if len(sys.argv)<2 else sys.argv[1]
pts=[]; obs=[]
h=26; s=34
for refq in ['drone2:312','tour:372','tour:380']:
    g,m=G[refq]; H,W=g.shape
    for y in range(h+s,H-h-s,26):
        for x in range(h+s,W-h-s,26):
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
C0=np.array([cam(q) for q in V],float); O=np.array(obs); ci=O[:,0].astype(int); pi=O[:,1].astype(int); uv=O[:,2:]
P0=np.array(pts)
def unpack(z): return C0[:,[0,1,2,3,4,6]]+z[:len(V)*6].reshape(-1,6)*np.array([.5,.5,.2,.3,.3,.3]), z[len(V)*6:].reshape(-1,2)
def res(z):
    c,p=unpack(z); r=[]
    for k in range(len(V)):
        m=ci==k; X=np.stack([p[pi[m],0],np.full(m.sum(),FY),p[pi[m],1]],1); cc=[*c[k,:5],C0[k,5],c[k,5]]; q,_=proj(X,cc); r.append(((q-uv[m])/3).ravel())
    return np.concatenate(r+[z[:len(V)*6]*2])
from scipy.sparse import lil_matrix
n=len(V)*6; S=lil_matrix((len(O)*2+n,n+len(pts)*2),dtype=int); r0=0
for k in range(len(V)):
    m=np.where(ci==k)[0]
    for i in m: S[r0:r0+2,k*6:k*6+6]=1; S[r0:r0+2,n+2*pi[i]:n+2*pi[i]+2]=1; r0+=2
for j in range(n): S[r0+j,j]=1
z=np.concatenate([np.zeros(n),P0.ravel()]); s0=least_squares(res,z,jac_sparsity=S,loss='soft_l1',x_scale='jac',max_nfev=40)
c,p=unpack(s0.x); r=res(s0.x)[:-n].reshape(-1,2)*3
print('px rms',np.median(np.linalg.norm(r,axis=1)))
D2={}
for k,q in enumerate(V):
    print(q,'moved',np.round(c[k]-C0[k,[0,1,2,3,4,6]],2)); D2[q]=[*map(float,c[k,:5]),float(C0[k,5]),float(c[k,5])]
OVR.update(D2); json.dump(OVR,open(D+'cams.json','w'),indent=0)
