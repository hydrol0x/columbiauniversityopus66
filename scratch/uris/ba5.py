# joint fit: cameras 372 374 380 382, facade parameters, sculpture points
import json,cv2,numpy as np
from scipy.optimize import least_squares
from orth import v,R,pose
import pnp
exec(open('ba.py').read().split('s=least_squares(')[0].split("def unpack")[0])      # obs, names, g0
from tri4 import F as SC
CAM=[372,374,380,382]
def pairs(a,b):
    ka,da=pnp.feat(a); kb,db=pnp.feat(b); m=[p for p,q in cv2.BFMatcher().knnMatch(da,db,k=2) if p.distance<.75*q.distance]; ua=np.array([ka[p.queryIdx].pt for p in m])/2; ub=np.array([kb[p.trainIdx].pt for p in m])/2
    P=pnp.plane(pose(a),ua); ok=~np.isnan(P[:,0]); ua,ub,P=ua[ok],ub[ok],P[ok]; pr,_=v.project(P,pose(b),v.K1); k=np.linalg.norm(pr-ub,axis=1)<6; print(a,b,k.sum()); return ua[k],ub[k],P[k][:,1]
PR=[(a,b,np.array(p),np.array(q),np.array(y)) for a,b,p,q,y in json.load(open('pairs.json'))]
N=len(names); KS=[k for k in SC if k!='Hw']; import tri4; X0=np.array([tri4.tri(SC[k])[0] for k in KS])
def split(q): f=dict(zip(names,q[:N])); c={s:[*q[N+6*i:N+6*i+5],55.5,q[N+6*i+5]] for i,s in enumerate(CAM)}; return f,c,q[N+24:].reshape(-1,3)
def res(q,full=False):
    f,cam,X=split(q); P,U=[],[]; per={}
    for s,y,uv,l,zl,Xo,Z in obs:
        if isinstance(l,str): x=f[l]
        elif l[0]=='c': x=f['c']+l[2]*f[l[1]]+l[3]*f['hw']
        elif l[0]=='s': x=f['c']+l[1]*f['s']+l[2]*f['sw']
        elif l[0]=='e': x=f['c']+l[1]*f['e']
        else: x=f['ct']+(l[1]-6.5)*f['p']
        z={'P':62.12,'Q':85.6}.get(zl) if zl in('P','Q') else f[zl] if zl else Z
        per.setdefault(s,[]).append(([x,y,z],uv,0 if zl is None else 1))
    r=[]
    for s,L in per.items(): p,_=v.project(np.array([a[0] for a in L],float),cam[s],v.K1); d=(p-np.array([a[1] for a in L])); d[:,1]*=np.array([a[2] for a in L]); r.append(d.ravel())
    for a,b,ua,ub,y in PR:
        ry=pnp.rayw(cam[a],ua); o=np.array(cam[a][:3]); t=(y-o[1])/ry[:,1]; p,_=v.project(o+ry*t[:,None],cam[b],v.K1); r.append(((p-ub)*.35).ravel())
    e=[]
    for i,k in enumerate(KS):
        for s,uv in SC[k].items(): p,_=v.project(X[i][None],cam[s],v.K1); e.append((p[0]-uv)*(.35 if s==380 else 1.))
    e=np.array(e)
    D=dict(zip(KS,X)); PRI=[]
    for k,t,sg in (('Q1',(-.6,54.9,50.1),(.15,.15,.12)),('P3',(3.5,53.15,47.7),(.2,.2,.15)),('A',(-2.9,51.0,49.5),(.2,.2,1))): PRI+=list((D[k]-np.array(t))/np.array(sg))
    if full: return e,KS,X,cam,f
    pr=[(f['xE']-24.55)/.12,(f['xW']+24.55)/.12,(f['tE']-24.95)/.15,(f['tW']+24.85)/.15]+[(cam[s][2]-48.05)/.1 for s in CAM]+[cam[s][6]/3 for s in CAM]
    return np.r_[np.concatenate(r),e.ravel(),np.array(pr),np.array(PRI)]
q0=np.r_[g0,np.concatenate([[*pose(s)[:5],pose(s)[6]] for s in CAM]),X0.ravel()]
s=least_squares(res,q0,loss='soft_l1',f_scale=.8,max_nfev=60); print('cost',s.cost, 'rms facade',np.sqrt(np.mean(res(s.x)[:200]**2))); e,KS,X,cam,f=res(s.x,True); print({k:round(float(a),2) for k,a in f.items()}); [print(k,np.round(c,2)) for k,c in cam.items()]
i=0
for k,x in zip(KS,X): n=len(SC[k]); print(k,np.round(x,2),np.round(np.linalg.norm(e[i:i+n],axis=1),1)); i+=n
json.dump({k:x.tolist() for k,x in zip(KS,X)},open('curl5.json','w')); J={}
for k,c in cam.items(): J[str(k)]=[round(float(t),3) for t in c]
json.dump(J,open('poses5.json','w'))
D=dict(zip(KS,X)); d=lambda a,b:round(float(np.linalg.norm(D[a]-D[b])),2); print('P',d('P1','P2'),d('P2','P3'),d('P3','P4'),d('P4','P1'),d('P1','P3'),d('P2','P4'),'Q',d('Q1','Q2'),d('Q1','Q3'),d('Q2','Q3'),'AK',d('A','K'),'AC',d('A','C'),'A-P2',d('A','P2'))
