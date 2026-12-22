import sys,json,types,numpy as np,cv2,os,math
S='/tmp/claude-0/s/948675706019/scratchpad'; R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ae107356632990aab'
sys.path[:0]=[R+'/tools',S]; sys.modules.setdefault('onnxruntime',types.ModuleType('onnxruntime'))
import video_match as V, bl
PF=R+'/poses_mine.json'; K=json.load(open(PF))
def frame(s,k=2): u=V.undistort(cv2.imread(f'{S}/all/f_{int(s)//2+1:04d}.jpg'),V.FOV,V.K1); return cv2.resize(u,(640*k,360*k),interpolation=cv2.INTER_LANCZOS4) if k!=1 else u
def proj(P,cam): return V.project(np.atleast_2d(np.array(P,float)),np.array(cam,float))       # undistorted pixels
def ray(cam,u,v): d=np.array([(u-320)/V.focal(cam[5]),(v-180)/V.focal(cam[5]),1.])@V.basis(cam[3],cam[4],cam[6]); return np.array(cam[:3]),d
def onplane(cam,u,v,a,b):           # vertical plane through a and b: returns distance along a->b, z, and depth
    o,d=ray(cam,u,v); a=np.array(a,float); t=np.array(b,float)-a; t/=np.linalg.norm(t); n=np.array([t[1],-t[0]]); s=((a-o[:2])@n)/(d[:2]@n); p=o+d*s; return round(float((p[:2]-a)@t),3),round(float(p[2]),3),round(float(s*np.linalg.norm(d)),1)
def oncyl(cam,u,v,c,r):             # vertical cylinder, near side: angle (deg), z
    o,d=ray(cam,u,v); q=o[:2]-np.array(c); A=d[:2]@d[:2]; B=q@d[:2]; C=q@q-r*r; D=B*B-A*C
    if D<0: return None
    s=(-B-math.sqrt(D))/A; p=o+d*s; return round(math.degrees(math.atan2(p[1]-c[1],p[0]-c[0])),2),round(float(p[2]),3)
def onz(cam,u,v,z): o,d=ray(cam,u,v); return np.round(o+d*(z-o[2])/d[2],3)
def fit(P,uv,cam,free=(0,1,2,3,4,6),it=60,rob=3.):
    P=np.array(P,float); uv=np.array(uv,float); cam=np.array(cam,float); lam=1e-2; st={0:.01,1:.01,2:.01,3:.02,4:.02,5:.05,6:.02}
    def res(c): q,z=proj(P,c); r=(q-uv); r[z<.1]=200; return r
    def cost(r): return (rob**2*np.log1p((r**2).sum(1)/rob**2)).sum()
    for _ in range(it):
        r=res(cam); w=1/(1+(r**2).sum(1)/rob**2); J=[]
        for n in free: c=cam.copy(); c[n]+=st[n]; J.append((res(c)-r)/st[n])
        J=np.stack(J,-1); A=np.einsum('i,ijk,ijl->kl',w,J,J); g=np.einsum('i,ijk,ij->k',w,J,r); i6=list(free).index(6) if 6 in free else None
        if i6 is not None: A[i6,i6]+=2.; g[i6]+=2.*cam[6]
        for _ in range(8):
            d=-np.linalg.solve(A+lam*np.diag(np.diag(A)+1e-6),g); c=cam.copy()
            for i,n in enumerate(free): c[n]+=d[i]
            if cost(res(c))<cost(r): cam=c; lam=max(lam*.3,1e-7); break
            lam*=5
    return cam,np.sqrt((res(cam)**2).sum(1))
def edges(bins,near=80,cam=None):
    global _B
    try: _B
    except NameError: _B={b['bin']:b for b in bl.load()}
    E=set()
    for n in bins:
        for t,p in _B[n]['S']:
            for i in range(len(p)):
                a,b=tuple(np.round(p[i],2)),tuple(np.round(p[(i+1)%len(p)],2)); E.add((min(a,b),max(a,b)))
    return E
def draw(im,cam,E,k=2,col=(0,0,255)):
    B=V.basis(cam[3],cam[4],cam[6]); o=np.array(cam[:3]); f=V.focal(cam[5])
    for a,b in E:
        a,b=(np.array(a)-o)@B.T,(np.array(b)-o)@B.T
        if a[2]<.3 and b[2]<.3: continue
        if a[2]<.3: a=b+(a-b)*(b[2]-.3)/(b[2]-a[2])
        if b[2]<.3: b=a+(b-a)*(a[2]-.3)/(a[2]-b[2])
        p=[(int(np.clip((q[0]/q[2]*f+320)*k,-9999,9999)),int(np.clip((q[1]/q[2]*f+180)*k,-9999,9999))) for q in (a,b)]; cv2.line(im,*p,col,1,cv2.LINE_AA)
    return im
def zoom(s,x0,y0,x1,y1,k=6,step=10,cam=None,E=None):
    im=frame(s,1); c=cv2.resize(im[y0:y1,x0:x1],((x1-x0)*k,(y1-y0)*k),interpolation=cv2.INTER_CUBIC)
    for g in range((x0+step-1)//step*step,x1,step): p=int((g-x0)*k); cv2.line(c,(p,0),(p,9 if g%50 else 18),(0,255,255),1); cv2.putText(c,str(g),(p+2,12),0,.38,(0,255,0),1); cv2.line(c,(p,c.shape[0]-6),(p,c.shape[0]),(0,255,255),1)
    for g in range((y0+step-1)//step*step,y1,step): p=int((g-y0)*k); cv2.line(c,(0,p),(9 if g%50 else 18,p),(0,255,255),1); cv2.putText(c,str(g),(2,p-2),0,.38,(0,255,0),1); cv2.line(c,(c.shape[1]-6,p),(c.shape[1],p),(0,255,255),1)
    return c
