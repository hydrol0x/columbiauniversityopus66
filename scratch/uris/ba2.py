import json,numpy as np
from scipy.optimize import least_squares
from orth import v,R
OLD=json.load(open('poses_old.json'))
F,T=69.6,84.4
# (sec, plane y, X read, Z read, x label, z label); labels: name or (name,sign) about axis
c=lambda n,s,w=0:('c',n,s,w)
O=[]
def head(sec,row,col,s,x0,x1,z0,z1=None):   # top edge of recess: left and right ends
    z1=z0 if z1 is None else z1; O.append((sec,F,x0,z0,c('a%d'%col,s,-1),row)); O.append((sec,F,x1,z1,c('a%d'%col,s,1),row))
head(380,'zU',3,-1,-21.65,-18.85,60.2); head(380,'zU',2,-1,-16.25,-13.4,60.25,60.28); head(380,'zU',1,-1,-10.65,-7.75,60.28); head(380,'zU',1,1,6.8,9.85,60.2); head(380,'zU',2,1,12.77,15.88,60.15,60.1); head(380,'zU',3,1,18.72,21.73,60.05,59.92)
head(380,'zM',3,-1,-21.6,-18.85,56.68); head(380,'zM',2,-1,-16.2,-13.35,56.68); head(380,'zM',1,-1,-10.6,-7.65,56.65); head(380,'zM',1,1,6.88,9.93,56.45); head(380,'zM',2,1,12.9,16.0,56.38,56.32); head(380,'zM',3,1,18.85,21.83,56.2,56.12)
head(380,'zG',3,-1,-21.6,-18.88,52.85); head(380,'zG',1,-1,-10.6,-7.6,52.75); head(380,'zG',1,1,6.95,10.08,52.4,52.35); head(380,'zG',2,1,13.0,16.15,52.2,52.12); head(380,'zG',3,1,18.98,21.85,52.02,51.98)
head(372,'zU',3,-1,-22.35,-19.3,60.05); head(372,'zU',2,-1,-16.65,-13.6,60.12); head(372,'zU',1,-1,-10.75,-7.68,60.15); head(372,'zU',1,1,6.9,10.0,60.25)
head(372,'zM',3,-1,-22.3,-19.3,56.35); head(372,'zM',2,-1,-16.5,-13.5,56.35); head(372,'zM',1,-1,-10.6,-7.7,56.4); head(372,'zM',3,1,18.85,21.9,56.55)
head(372,'zG',3,-1,-22.05,-19.2,52.22); head(372,'zG',2,-1,-16.4,-13.5,52.27); head(372,'zG',1,-1,-10.65,-7.65,52.28); head(372,'zG',1,1,7.0,10.0,52.4)
for x,z,l in ((-5.8,59.35,-1),(-4.68,59.35,1)): O.append((380,F,x,z,('s',-1,l),'sU')); 
for x,z,l in ((3.65,59.3,-1),(4.82,59.28,1)): O.append((380,F,x,z,('s',1,l),'sU'))
for x,z,l in ((-5.75,55.72,-1),(-4.62,55.72,1)): O.append((380,F,x,z,('s',-1,l),'sM'))
for x,z,l in ((3.7,55.62,-1),(4.9,55.58,1)): O.append((380,F,x,z,('s',1,l),'sM'))
for x,z,l in ((-5.75,52.65,-1),(-4.6,52.65,1)): O.append((380,F,x,z,('s',-1,l),'sG'))
for x,z,l in ((3.75,52.48,-1),(4.95,52.45,1)): O.append((380,F,x,z,('s',1,l),'sG'))
for x,z,l in ((-5.75,59.2,-1),(-4.58,59.2,1)): O.append((372,F,x,z,('s',-1,l),'sU'))
for x,z,l in ((3.75,59.28,-1),(4.88,59.28,1)): O.append((372,F,x,z,('s',1,l),'sU'))
for x,z,l in ((-5.72,55.48,-1),(-4.55,55.48,1)): O.append((372,F,x,z,('s',-1,l),'sM'))
for x,z,l in ((-5.7,52.28,-1),(-4.5,52.28,1)): O.append((372,F,x,z,('s',-1,l),'sG'))
for x,z,l in ((3.82,52.33,-1),(4.98,52.33,1)): O.append((372,F,x,z,('s',1,l),'sG'))
# entrance head, grille
for sec,x,z,s in ((380,-2.6,51.33,-1),(380,1.78,51.27,1),(372,-2.55,51.05,-1),(372,1.85,51.05,1)): O.append((sec,F,x,z,('e',s),'zE'))
# corners
O+= [(380,F,24.35,61.85,'xE','P'),(372,F,-24.75,62.0,'xW','P'),(372,F,24.38,62.15,'xE','P')]
O+= [(380,T,-23.95,84.3,'tW','Q'),(372,T,-23.75,85.1,'tW','Q'),(380,T,24.4,80.0,'tE',None),(372,T,25.0,75.4,'tE',None),(380,T,-24-.1,72,'tW',None),(372,T,-23.75,75,'tW',None)]
O+= [(380,T,24.8,72,'tE',None)]
# tower mullions (z at rows): spandrel bottoms 75.0, 71.5 etc.
for k,x in enumerate((-18.35,-15.4,-12.5,-9.75,-6.95,-4.2,-1.35,1.55,4.45,7.45,10.35,13.25,16.15,19.0)): O.append((380,T-.0,x,74,('m',k),None))
for k,x in ((0,-18.35),(1,-15.45),(2,-12.4),(3,-9.45),(4,-6.6),(5,-3.7),(6,-.75),(7,2.15),(12,16.45),(13,19.35)): O.append((372,T,x,74.2,('m',k),None))
C0={s:np.array(OLD[str(s)],float) for s in (380,372)}
obs=[]
for s,y,X,Z,l,zl in O:
    uv,_=v.project(np.array([[X,y,Z]],float),C0[s],v.K1); obs.append((s,y,uv[0],l,zl,X,Z))
names=['c','a1','a2','a3','hw','s','sw','e','ct','p','zU','zM','zG','sU','sM','sG','zE','xE','xW','tE','tW','F','T']; g0=[-.1,8.6,14.6,20.5,1.5,4.6,.6,2.15,.1,2.95,60.2,56.5,52.4,59.3,55.6,52.4,51.2,24.45,-24.6,25.05,-24.85,69.5,84.6]
def unpack(q): return dict(zip(names,q[:len(names)])),{380:np.r_[q[-12:-7],55.5,q[-7]],372:np.r_[q[-6:-1],55.5,q[-1]]}
def res(q,full=False):
    f,cam=unpack(q); r=[]
    for s,y,uv,l,zl,X,Z in obs:
        y=f['F'] if y==F else f['T']
        if isinstance(l,str): x=f[l]
        elif l[0]=='c': x=f['c']+l[2]*f[l[1]]+l[3]*f['hw']
        elif l[0]=='s': x=f['c']+l[1]*f['s']+l[2]*f['sw']
        elif l[0]=='e': x=f['c']+l[1]*f['e']
        else: x=f['ct']+(l[1]-6.5)*f['p']
        z={'P':62.12,'Q':85.6}.get(zl,None) if zl in('P','Q') else f[zl] if zl else Z
        p,_=v.project(np.array([[x,y,z]],float),cam[s],v.K1); d=p[0]-uv
        if zl is None: d=d*[1,0]
        r.append(d)
    r=np.array(r)
    if full: return r
    pr=[(f['xE']-24.45)/.15,(f['xW']+24.6)/.15,(f['tE']-25.05)/.15,(f['tW']+24.85)/.15]
    pr+=[(f['F']-69.5)/.15,(f['T']-84.65)/.15]
    for s in(380,372): pr+=[(cam[s][2]-48.0)/.3,cam[s][6]/3]
    return np.r_[(r.ravel()),np.array(pr)*.7]
q0=np.r_[g0,C0[380][:5],C0[380][6],C0[372][:5],C0[372][6]]
s=least_squares(res,q0,loss='soft_l1',f_scale=.7); f,cam=unpack(s.x); print({k:round(float(a),2) for k,a in f.items()}); print({k:np.round(a,2).tolist() for k,a in cam.items()}); r=res(s.x,True); print('rms px',np.sqrt((r**2).mean())); 
for o,e in zip(obs,r):
    if np.abs(e).max()>1.1: print(o[0],o[3:],np.round(e,1))
P=json.load(open(R+'/poses_mine.json'))
for k in cam: P[str(k)]=[round(float(a),3) for a in cam[k]]
json.dump(P,open(R+'/poses_mine.json','w'),indent=0)
