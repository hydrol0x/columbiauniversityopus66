# solve a film camera from points on lines that run along x: L=[(y,z,[(u,v)..])]; y or z may be a name (free); C=[((x,y,z),(u,v))]
import sys,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/upground')
from kterr import *
def lines(t,LS,C,guess=None,sg=(8,8,3,8,6,3),free={}):
    c0=np.array(cam('tour',t),float); c0=np.array([*c0[:5],c0[6]]); c0=c0 if guess is None else np.array(guess,float); names=list(free); n=sum(len(l[2]) for l in LS)
    # start for the x of every point on a line
    def val(q,F): return F[q] if isinstance(q,str) else q
    def unpack(d): c=c0+d[:6]; F={k:free[k]+d[6+i] for i,k in enumerate(names)}; return c,F,d[6+len(names):]
    xs=[]
    for y,z,p in LS:
        for u in p:
            g=np.arange(c0[0]-25,c0[0]+3,.25); yy=val(y,free); zz=val(z,free); q=P(c0,np.stack([g,g*0+yy,g*0+zz],-1)); B=np.array(v.basis(c0[3],c0[4],c0[5])); dep=((np.stack([g,g*0+yy,g*0+zz],-1)-c0[:3])@B.T)[:,2]; e=np.hypot(*(q-np.array(u)).T); e[dep<.3]=1e9; xs.append(g[e.argmin()])
    def f(d):
        c,F,x=unpack(d); X=[];U=[];i=0
        for y,z,p in LS:
            for u in p: X.append((x[i],val(y,F),val(z,F))); U.append(u); i+=1
        for a,u in C: X.append([val(q,F) for q in a]); U.append(u)
        return np.concatenate([((P(c,X)-np.array(U))/4).ravel(),d[:6]/np.array(sg),d[6:6+len(names)]/.3])
    r=least_squares(f,np.concatenate([np.zeros(6+len(names)),xs]),loss='soft_l1'); c,F,x=unpack(r.x); m=(len(LS) and n)+len(C); e=(f(r.x)[:2*m]*4).reshape(-1,2); print(t,'cam',c.round(2),{k:round(float(a),3) for k,a in F.items()},'px rms',np.sqrt((e**2).mean()).round(1)); print('  x of line points',x.round(2)); return c,F
def onz(c,uv,z): 
    B=np.array(v.basis(c[3],c[4],c[5])); fwd=B[2]; r=least_squares(lambda q:(P(c,[q[0],q[1],z])-np.array(uv))/100,[c[0]+fwd[0]*4,c[1]+fwd[1]*4]); return r.x.round(2)
def resid(c,LS,F):
    for y,z,p in LS:
        yy=F.get(y,y); zz=F.get(z,z); o=[]
        for u in p:
            r=least_squares(lambda q:(P(c,[q[0],yy,zz])-np.array(u))/50,[c[0]-5]); o.append((P(c,[r.x[0],yy,zz])-np.array(u)).round(0).tolist())
        print('   ',y,z,o)
