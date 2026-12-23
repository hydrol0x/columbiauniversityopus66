"""my cameras for the two buildings. keys film:file (file number of f_%04d.jpg)
 cam.py zoom OUT KEY U V W [K]            raw cut-out with pixel ticks (undistorted picture), K times enlarged
 cam.py fit KEY [fov free 0/1/2]          solve from pts_KEY.txt lines: u v x y z  (pixels of the undistorted 4K picture)
 cam.py wire OUT KEY [U V W]              known corners of the buildings over the picture
 cam.py ortho OUT KEY AXIS VAL A0 A1 Z0 Z1 PPM [flip]    picture laid flat on plane x=VAL or y=VAL or z=VAL, grid each metre
 cam.py px KEY AXIS VAL U V [U V ...]     where pixels meet a plane"""
import sys,os,json,math,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; D=S+'cepsr/ba/'
sys.path.insert(0,D); 
W,H=3840,2160
LENS={'tour':(55.5,-.08,.01),'feb21':(37.5,.064,0.),'drone1':(50.,0.,0.),'drone2':(50.,0.,0.),'kid':(58.,-.161,0.),'oct23':(37.5,.064,0.)}
CJ=D+'cams.json'
if os.path.exists(D+'lens.json'): LENS.update({k:tuple(v) for k,v in json.load(open(D+'lens.json')).items()})
def cams(): return json.load(open(CJ)) if os.path.exists(CJ) else {}
def basis(yaw,pitch,roll):
    a,b,r=(math.radians(q) for q in (yaw,pitch,roll)); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(f,u0); s/=np.linalg.norm(s); return np.stack([s,-np.cross(s,f),f])
def focal(fov): return H/2/math.tan(math.radians(fov)/2)
def project(P,c): q=(np.asarray(P,float)-np.array(c[:3]))@basis(c[3],c[4],c[6]).T; z=q[:,2]; return q[:,:2]/np.where(np.abs(z)<1e-3,1e-3,z)[:,None]*focal(c[5])+[W/2,H/2],z
def cam(k):
    C=cams()
    if k in C: return C[k]
    st=json.load(open(D+'start.json'))
    if k in st: return st[k]
    f,n=k.split(':'); c=json.load(open(f'{S}refvid/{f}.poses.json'))[str(2*(int(n)-1))]; c[5]=LENS[f][0]; return c
def img(k):
    f,n=k.split(':'); i=cv2.imread(f'{S}refvid/{f}/f_{int(n):04d}.jpg'); fov,k1,k2=LENS[f]
    if k1==0: return i
    F=focal(fov); y,x=np.mgrid[0:H,0:W].astype(np.float32); p=np.stack([(x-W/2+.5)/F,(y-H/2+.5)/F],-1); r2=(p**2).sum(-1,keepdims=True); q=p*(1+k1*r2+k2*r2*r2)*F; return cv2.remap(i,(q[...,0]+W/2-.5).astype(np.float32),(q[...,1]+H/2-.5).astype(np.float32),cv2.INTER_CUBIC)
def ray(c,uv): d=np.concatenate([(np.asarray(uv,float)-[W/2,H/2])/focal(c[5]),np.ones((len(uv),1))],1)@basis(c[3],c[4],c[6]); return d
def onplane(c,uv,ax,val): d=ray(c,uv); i='xyz'.index(ax); t=(val-c[i])/d[:,i]; return np.array(c[:3])+d*t[:,None]
def ticks(i,x0,y0,k,step=50):
    h,w=i.shape[:2]
    for u in range((x0//step+1)*step,x0+int(w/k),step): X=int((u-x0)*k); cv2.line(i,(X,0),(X,14 if u%(step*2) else 24),(0,0,255),2); (u%(step*2)==0) and cv2.putText(i,str(u),(X-28,42),0,.6,(0,0,255),2)
    for v in range((y0//step+1)*step,y0+int(h/k),step): Y=int((v-y0)*k); cv2.line(i,(0,Y),(14 if v%(step*2) else 24,Y),(0,0,255),2); (v%(step*2)==0) and cv2.putText(i,str(v),(28,Y+6),0,.6,(0,0,255),2)
    return i
def cut(i,U,V,w,k,h=None): h=h or w*9//16; x=int(max(0,min(W-w,U-w//2))); y=int(max(0,min(H-h,V-h//2))); return ticks(cv2.resize(i[y:y+h,x:x+w],None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC),x,y,k)
def ortho(i,c,ax,val,a0,a1,z0,z1,ppm,flip=False,grid=True,inv=False):
    w,h=int((a1-a0)*ppm),int((z1-z0)*ppm); gx,gz=np.meshgrid(a0+(np.arange(w)+.5)/ppm,z1-(np.arange(h)+.5)/ppm); o=np.full(gx.shape,float(val)); P={'x':(o,gx,gz),'y':(gx,o,gz),'z':(gx,gz,o)}[ax]; uv,z=project(np.stack(P,-1).reshape(-1,3),c); m=uv.reshape(h,w,2).astype(np.float32); r=cv2.remap(i,m[...,0]-.5,m[...,1]-.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    if flip: r=r[:,::-1].copy()
    if grid:
        st=1 if ppm>=35 else 2 if ppm>=18 else 5
        for g in range(math.ceil(a0/st)*st,int(a1)+1,st): X=int((g-a0)*ppm); X=w-X if flip else X; cv2.line(r,(X,0),(X,10),(0,0,255),2); cv2.line(r,(X,h-10),(X,h),(0,0,255),2); cv2.putText(r,str(g),(X-14,28),0,.5,(0,0,255),1,16)
        for g in range(math.ceil(z0/st)*st,int(z1)+1,st): Y=int((z1-g)*ppm); cv2.line(r,(0,Y),(10,Y),(0,0,255),2); cv2.line(r,(w-10,Y),(w,Y),(0,0,255),2); cv2.putText(r,str(g),(13,Y+5),0,.5,(0,0,255),1,16)
    return r
def fitk(ks,free=1):      # several frames of one film together: own camera each, one lens (vertical fov and first distortion term)
    from scipy.optimize import least_squares
    F=ks[0].split(':')[0]; C=cams(); st=json.load(open(D+'start.json')); Q=[np.array([[float(q) for q in l.split('#')[0].split()] for l in open(D+f'pts_{k.replace(":","_")}.txt') if l.split('#')[0].strip()]) for k in ks]; c0=[np.array(C.get(k) or st[k],float) for k in ks]; idx=[0,1,2,3,4,6]
    k0=LENS[F][1]
    def full(p): return [np.concatenate([p[6*i:6*i+5],[p[-2]],[p[6*i+5]]]) for i in range(len(ks))],p[-1]
    def pr(X,c,k): q=(X-c[:3])@basis(c[3],c[4],c[6]).T; xy=q[:,:2]/q[:,2:]; r2=(xy**2).sum(1,keepdims=True); return xy*(1+k*r2)*focal(c[5])+[W/2,H/2]
    def f(p): cc,k=full(p); return np.concatenate([(pr(A[:,2:5],c,k)-A[:,:2]).ravel() for A,c in zip(Q,cc)])
    p0=np.concatenate([np.concatenate([c[idx] for c in c0]),[c0[0][5],k0]]); r=least_squares(f,p0,loss='soft_l1',f_scale=3,x_scale=np.concatenate([np.ones(len(p0)-1),[.02]])); cc,k=full(r.x); print('lens fov %.2f k1 %.4f'%(r.x[-2],k))
    for q,A,c in zip(ks,Q,cc):
        print(q,np.round(c,3).tolist()); e=pr(A[:,2:5],c,k)-A[:,:2]; [print(f'  {a[0]:6.0f} {a[1]:6.0f}  {a[2]:8.2f} {a[3]:8.2f} {a[4]:7.2f}   off {np.hypot(*d):5.1f} px  ({d[0]:+.1f} {d[1]:+.1f})') for a,d in zip(A,e)]; C[q]=np.round(c,4).tolist()
    json.dump(C,open(CJ,'w'),indent=0); L=json.load(open(D+'lens.json')) if os.path.exists(D+'lens.json') else {}; L[F]=[float(r.x[-2]),float(k),0.]; json.dump(L,open(D+'lens.json','w'))
def fit(k,free=0):
    from scipy.optimize import least_squares
    A=np.array([[float(q) for q in l.split('#')[0].split()] for l in open(D+f'pts_{k.replace(":","_")}.txt') if l.split('#')[0].strip()]); g=A[0,:] if False else None
    uv,X=A[:,:2],A[:,2:5]; C=cams(); st=json.load(open(D+'start.json')).get(k) or cam(k); st=np.array(st,float); idx=[0,1,2,3,4,6]+([5] if free else [])
    def f(p,full=False): c=st.copy(); c[idx]=p; r=project(X,c)[0]-uv; return c if full else r.ravel()
    r=least_squares(f,st[idx],loss='soft_l1',f_scale=3,x_scale=[1,1,1,1,1,1]+([1] if free else [])); c=f(r.x,True); e=np.hypot(*(project(X,c)[0]-uv).T)
    print(k,'cam',np.round(c,3).tolist()); [print(f'  {u:6.0f} {v:6.0f}  {x:8.2f} {y:8.2f} {z:7.2f}   off {q:5.1f} px  ({a:+.1f} {b:+.1f})') for (u,v),(x,y,z),q,(a,b) in zip(uv,X,e,project(X,c)[0]-uv)]; C[k]=np.round(c,4).tolist(); json.dump(C,open(CJ,'w'),indent=0); return c
# known corners: Pupin and Schapiro from lidar
def wires():
    L=[]; r=lambda x0,y0,x1,y1,z:[((x0,y0,z),(x1,y0,z)),((x1,y0,z),(x1,y1,z)),((x1,y1,z),(x0,y1,z)),((x0,y1,z),(x0,y0,z))]
    XA,XB,XE,XD=-90.65,-76.8,-48.8,-34.95; YS,YM,YN=179.85,182.85,199.15; pl=[(XA,YS),(XB,YS),(XB,YM),(XE,YM),(XE,YS),(XD,YS),(XD,YN),(XA,YN)]
    for z in (47.6,51.1,67.7,68.6,75.2,75.7,79.72): L+=[((*a,z),(*b,z)) for a,b in zip(pl,pl[1:]+pl[:1])]
    L+=[((*a,47.),(*a,79.7)) for a in pl]
    xa,xb,ys,yn=-19.71,20.49,160.75,194.65
    for z in (53.75,79.6,86.72): L+=r(xa,ys,xb,yn,z)
    L+=[((x,y,47.),(x,y,86.7)) for x in (xa,xb) for y in (ys,yn)]
    for xo,xi,xp in ((-25.62,xa,-26.70),(26.42,xb,27.50)):
        for z in (53.6,72.,73.,80.25): L+=r(min(xo,xi),164.5,max(xo,xi),190.6,z)
        for z in (53.3,53.75,80.25): L+=[((xp,170.5,z),(xp,184.6,z)),((xo,170.5,z),(xp,170.5,z)),((xo,184.6,z),(xp,184.6,z))]
        L+=[((x,y,46.),(x,y,80.25)) for x,y in ((xo,164.5),(xi,164.5),(xo,190.6),(xp,170.5),(xp,184.6))]
    return L
def wire(i,c,L=None):
    for a,b in L or wires():
        t=np.linspace(0,1,41)[:,None]; P=np.array(a)*(1-t)+np.array(b)*t; uv,z=project(P,c)
        for j in range(40):
            if z[j]>.5 and z[j+1]>.5 and np.abs(uv[j:j+2]).max()<20000: cv2.line(i,tuple(int(q) for q in uv[j]),tuple(int(q) for q in uv[j+1]),(0,0,255),3,16)
    return i
def main(a):
    k=a[0]
    if k=='zoom': U,V,w=(int(q) for q in a[3:6]); K=float(a[6]) if len(a)>6 else 1; cv2.imwrite(a[1],cut(img(a[2]),U,V,w,K))
    elif k=='fit': fit(a[1],int(a[2]) if len(a)>2 else 0)
    elif k=='fitk': fitk(a[1:])
    elif k=='wire': i=wire(img(a[2]),cam(a[2])); cv2.imwrite(a[1],cv2.resize(i,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA) if len(a)<5 else cut(i,int(a[3]),int(a[4]),int(a[5]),1800/int(a[5])))
    elif k=='ortho': cv2.imwrite(a[1],ortho(img(a[2]),cam(a[2]),a[3],*(float(q) for q in a[4:10]),flip=len(a)>10))
    elif k=='px': q=np.array(a[4:],float).reshape(-1,2); [print(f'{u:.0f} {v:.0f} -> {p[0]:.2f} {p[1]:.2f} {p[2]:.2f}') for (u,v),p in zip(q,onplane(cam(a[1]),q,a[2],float(a[3])))]
if __name__=='__main__': main(sys.argv[1:])
