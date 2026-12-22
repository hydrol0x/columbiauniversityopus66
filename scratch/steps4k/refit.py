# refit.py VIEW FLIGHT[,FLIGHT] U0 U1 : move the camera a little until the edges of the steps lie on the edges in the film; saves D/cams.json
import sys,json,os; a=sys.argv[1:]; sys.argv=['u']; S='/tmp/claude-0/s/948675706019/scratchpad/'; D=S+'steps4k/'; sys.path.insert(0,D)
import importlib.util as iu, numpy as np, cv2
import unroll as U; F=U.F; v=U.v
def edges(i,u0,u1,du=.25):
    s,r,d,top,bot,L,n=U.steps(i); rz=(top-bot)/n; run=L/n; us=np.arange(u0,u1,du); P=[];sg=[]
    for k in range(n):
        z=top-(n-1-k)*rz; y=k*run
        for zz,g in ((z,1),(z-rz,-1)):
            for t in us:
                P.append([t,r[1]+y,zz] if d=='N' else [t,r[3]-y,zz] if d=='S' else [r[0]+y,t,zz] if d=='E' else [r[2]-y,t,zz]); sg.append(g)
    return np.array(P),np.array(sg)
def refit(q,ids,u0,u1,verbose=1):
    f,s=F.view(q); c=list(F.cam(f,s)); img=cv2.cvtColor(F.film(f,s),cv2.COLOR_BGR2GRAY).astype(np.float32); F.size(3840,2160); P=[];G=[]
    for i in ids: p,g=edges(i,u0,u1); P.append(p);G.append(g)
    P=np.vstack(P);G=np.hstack(G)
    def cost(c,I,px):
        uv,d=v.project(P,c); m=uv.astype(np.float32); ok=(d>.5)&(uv[:,0]>8)&(uv[:,0]<3832)&(uv[:,1]>px+2)&(uv[:,1]<2158-px)
        if ok.sum()<50: return 0
        A=cv2.remap(I,m[:,0:1],m[:,1:2]-px,cv2.INTER_LINEAR)[:,0]; B=cv2.remap(I,m[:,0:1],m[:,1:2]+px,cv2.INTER_LINEAR)[:,0]; r=np.log((A+4)/(B+4))*G; return np.tanh(r*6)[ok].mean()
    rg=np.random.default_rng(1); best=np.array(c,float); sig=np.array([0,.25,.12,.006,.006,.25,.004]); names='x y z yaw pitch fov roll'
    # poses are [x,y,z,yaw,pitch,fov,roll]; angles in degrees or radians are found by size
    deg=abs(c[4])>1.6 or abs(c[3])>7; sig[3:5]*=57.3 if deg else 1; sig[6]*=57.3 if deg else 1; sig[5]=0
    I0=[(cv2.GaussianBlur(img,(0,0),bl),px) for bl,px in ((9,9),(5,6),(2.5,4),(1.5,3))]; c0=best.copy()
    wide=np.array([0,.9,.30,.9,.9,0,.45]); wide[3:5]*=1 if deg else 1/57.3; wide[6]*=1 if deg else 1/57.3
    P0,G0=P,G; P,G=P[::4],G[::4]; C=[c0+rg.normal(size=7)*wide*rg.choice([.3,.7,1.]) for _ in range(5000)]+[c0]; sc=[cost(z,I0[0][0],9) for z in C]; top=[]
    for i in np.argsort(sc)[::-1]:
        if all(np.abs((C[i]-z)[[1,2]]).max()>.12 or np.abs((C[i]-z)[[3,4]]).max()>.3 for z in top): top.append(C[i])
        if len(top)>=9: break
    res=[]
    for z0 in top:
        z=z0.copy(); 
        for (I,px),N,k in zip(I0,(500,400,300,0),(.8,.35,.15,.06)):
            b=cost(z,I,px)
            for t in range(N):
                y=z+rg.normal(size=7)*sig*k*(rg.random(7)<.5); e=cost(y,I,px)
                if e>b: b,z=e,y
        res.append((cost(z,I0[2][0],4),z))
    res.sort(key=lambda r:-r[0]); P,G=P0,G0
    if verbose: 
        for b,z in res[:4]: print('  ',round(float(b),3),np.round(z-c0,3))
    best=res[0][1]
    for (I,px),k in ((I0[2],.12),(I0[3],.05)):
        b=cost(best,I,px)
        for t in range(700):
            y=best+rg.normal(size=7)*sig*k*(rg.random(7)<.5); e=cost(y,I,px)
            if e>b: b,best=e,y
    return best.tolist(),float(b)
if __name__=='__main__':
    fn=D+'cams.json'; J=json.load(open(fn)) if os.path.exists(fn) else {}
    c,b=refit(a[0],[int(t) for t in a[1].split(',')],float(a[2]),float(a[3])); J[a[0]+'/'+a[1]]=c; json.dump(J,open(fn,'w')); print(a[0],b)
