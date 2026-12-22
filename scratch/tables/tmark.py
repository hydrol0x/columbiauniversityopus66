# mk.py OUT VIEW ... : film with the outlines and numbers of our tables drawn on it (undistorted 4K, grid every 200 px)
from gp import *
import cv2,re,gp; _z=gp._z
SRC='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a3d960e7f8a8ede3b/src/area_tables.cpp'
def tables():
    t=open(SRC).read(); T=[]
    a=t.index('// round tables with three strap seats'); b=t.index('put(w, "tb_strap3"')
    for m in re.finditer(r'\{(-?[\d.]+)f?, (-?[\d.]+)f?, (-?[\d.]+)f?\}',t[a:b]): T.append(('S',*map(float,m.groups())))
    for m in re.finditer(r'\bL\{(-?[\d.]+)f?, (-?[\d.]+)f?, (-?[\d.]+)f?\}',t): T.append(('L',*map(float,m.groups())))
    for m in re.finditer(r'cafe\(w, (-?[\d.]+)f?, (-?[\d.]+)f?, (-?[\d.]+)f?',t): T.append(('C',*map(float,m.groups())))
    return T
A=np.concatenate([_z[f+'_x'].reshape(-1,3) for f in ('tour','feb21','kid') if f+'_x' in _z]); A=A[np.isfinite(A).all(1)]
import os,pickle
CF='gz.pkl'; CZ=pickle.load(open(CF,'rb')) if os.path.exists(CF) else {}
def gz2(x,y):
    k=(round(x,1),round(y,1))
    if k not in CZ:
        d=np.abs(A[:,0]-x)+np.abs(A[:,1]-y); r=1.; q=A[d<r]
        while len(q)<12 and r<6: r*=1.5; q=A[d<r]
        CZ[k]=float(np.percentile(q[:,2],15)) if len(q) else None
    return CZ[k]
def mark(q,T,W=1900):
    f,s=F.view(q); u=F.film(f,s); c=F.cam(f,s); P=lambda X:v.project(np.array(X,float),c); t=np.linspace(0,2*np.pi,33)
    for g in range(200,3840,200): cv2.line(u,(g,0),(g,14),(0,255,255),2); cv2.putText(u,str(g),(g-30,44),0,1,(0,255,255),2)
    for g in range(400,2160,200): cv2.line(u,(0,g),(14,g),(0,255,255),2); cv2.putText(u,str(g),(18,g+10),0,1,(0,255,255),2)
    for i,(k,x,y,d) in enumerate(T):
        if math.hypot(x-c[0],y-c[1])>45: continue
        z=gz2(x,y)
        if z is None: continue
        uv,dp=P([(x,y,z)])
        if dp[0]<1 or not(-200<uv[0][0]<4040 and 0<uv[0][1]<2400): continue
        if k in 'SC': rings=[(.457,.775),(.95,0)]
        else: rings=[]
        for r,h in rings: uv2,_=P([(x+r*math.cos(a),y+r*math.sin(a),z+h) for a in t]); cv2.polylines(u,[np.int32(uv2)],False,(0,255,0) if h else (0,140,255),3,cv2.LINE_AA)
        if k=='L':
            a=math.radians(d); R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]); uv2,_=P([(*(R@np.array(p)+[x,y]),z+.745) for p in ((-.4,-.9),(.4,-.9),(.4,.9),(-.4,.9),(-.4,-.9))]); cv2.polylines(u,[np.int32(uv2)],False,(0,255,0),3)
        a_,_=P([(x,y,z+.775)]); cv2.putText(u,f'{k}{i}',(int(a_[0][0])-20,int(a_[0][1])-26),0,1.3,(0,0,0),7); cv2.putText(u,f'{k}{i}',(int(a_[0][0])-20,int(a_[0][1])-26),0,1.3,(60,255,60),3)
    cv2.putText(u,q,(1500,60),0,1.8,(0,0,0),9); cv2.putText(u,q,(1500,60),0,1.8,(0,255,255),4); return u
if __name__=='__main__':
    T=tables(); 
    if sys.argv[1]=='list': [print(i,t) for i,t in enumerate(T)]; sys.exit()
    n=2; R=[]
    for q in sys.argv[2:]:
        q,*cr=q.split('@'); 
        try: u=mark(q,T)
        except SystemExit as e: print(e); continue
        if cr: x0,y0,w=map(int,cr[0].split(',')); u=u[y0:y0+w*9//16,x0:x0+w]
        else: u=u[540:]
        R.append(cv2.resize(u,(1000,int(1000*u.shape[0]/u.shape[1])),interpolation=cv2.INTER_AREA))
    rows=[]
    for k in range(0,len(R),n):
        r=R[k:k+n]; h=max(i.shape[0] for i in r); rows.append(np.hstack([np.pad(i,((0,h-i.shape[0]),(0,0),(0,0))) for i in r]+[np.zeros((h,1000,3),np.uint8)]*(n-len(r))))
    cv2.imwrite(sys.argv[1],np.vstack(rows),[1,90]); pickle.dump(CZ,open(CF,'wb'))
