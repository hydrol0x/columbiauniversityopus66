import sys,json,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/butler4k_l'); from obs import O; from scipy.optimize import least_squares
XC,BAY,YF=-.37,3.655,-210.0
def R(y,p,r):
    a,b,r=np.radians([y,p,r]); f=np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)]); u0=np.array([0,0,1.])*np.cos(r)+np.array([np.sin(a),-np.cos(a),0])*np.sin(r); s=np.cross(f,u0); s/=np.linalg.norm(s); u=np.cross(s,f); return np.stack([s,-u,f])
def proj(P,c,f,k,k2=0,k3=0): q=(P-c[:3])@R(*c[3:6]).T; xy=q[:,:2]/q[:,2:]; r2=(xy**2).sum(1,keepdims=True); return xy*(1+k*r2+k2*r2*r2+k3*r2**3)*f+[1920,1080]
F=['A','B','C']
def pts(o,s):   # structure s: hw_g zs zh | hw_a zs zh ya | hw_u zs zh yu bu
    P=[]
    for g,k,c,u,v in o:
        if g=='g': hw,z0,z1,y,b=s[0],s[1],s[2],YF,s[13]
        elif g=='a': hw,z0,z1,y,b=s[3],s[4],s[5],s[6],s[13]
        else: hw,z0,z1,y,b=s[7],s[8],s[9],s[10],s[11]
        P.append([XC+k*b+np.sign(k)*s[12]*1+(hw if c in(0,2) else -hw),y,z1 if c<2 else z0])
    return np.array(P)
def res(x):
    s=np.r_[x[:1],42.97,x[1:12-1],x[34],x[35]]; r=[]
    for i,f in enumerate(F):
        c=x[11+6*i:17+6*i]; fo=x[29 if f=='A' else 30]; o=O[f]; r.append((proj(pts(o,s),c,fo*1000,*x[31:34])-np.array([[q[3],q[4]] for q in o])).ravel())
    r.append([(7*x[35]+x[34]-7*BAY)*1000]); return np.concatenate(r)
x0=np.r_[.72,45.75,.65,62.7,65.06,-210.35,.65,68.7,70.5,-218,3.655, 0,-156,60,-90,-12,-2, 0,-166,58,-90,-12,-2, 0,-140,58,-90,-5,-2, 3.1,3.1,0,0,0,0,3.655]
if __name__=='__main__':
    r=least_squares(res,x0,loss='soft_l1',f_scale=2,x_scale=np.r_[np.ones(11)*.1,np.ones(18),np.ones(5)*.1,.1,.01]); x=r.x; print('centre extra',x[34],'bay',x[35]); e=res(x)[:-1].reshape(-1,2); print('rms px',np.sqrt((e**2).mean()), 'median',np.median(np.hypot(*e.T)))
    print('ground hw %.3f sill 42.97 head %.3f | attic hw %.3f sill %.3f head %.3f y %.2f | upper hw %.3f sill %.3f head %.3f y %.2f bay %.3f'%tuple(x[:11]))
    for i,f in enumerate(F): print(f,x[11+6*i:17+6*i].round(3))
    print('f',x[29:31]*1000,'k1',x[31]); J=r.jac; C=np.linalg.pinv(J.T@J)*2; print('sd',np.sqrt(np.diag(C))[:11].round(3))
    json.dump({f:[*x[11+6*i:17+6*i],x[29 if f=='A' else 30]*1000,*x[31:34]] for i,f in enumerate(F)},open('/tmp/claude-0/s/948675706019/scratchpad/butler4k_l/ba.json','w'))
    if 'res' in sys.argv:
        j=0
        for f in F:
            for g in 'gau':
                m=[(q,e[j+n]) for n,q in enumerate(O[f]) if q[0]==g]
                if m: print(f,g,' '.join('%d%s(%.0f,%.0f)'%(q[1],['TL','TR','BL','BR'][q[2]],d[0],d[1]) for q,d in m if q[1]%2==1 or q[1]==0))
            j+=len(O[f])
