import sys,json,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
from scipy.optimize import least_squares
b=json.load(open('ba.json')); U=b['U']; U['Q1']=22.2; U['0']=0; U['Ac']=15.72; Z=b['Z']; Z['cr']=53.0; Z['cA']=52.87
YC=-39.75; XW=99.97
P={'924':([79,-14.5,47.3,-87,8,0],[('C1i',1,'I1',50,164),('C1o',1,'I1',42,162),('C1i',-1,'I1',97,173.5),('C1o',-1,'I1',105,175.5),('0',1,'cr',76,150.5),('Q1',-1,'B',197,223),('C1o',-1,'B',104.5,219.5),('R1i',-1,'S2b',139,158.5),('Q1',-1,'K',199,142),('R1o',-1,'I1',146,184),('Ac',-1,'cA',172,179),('C1i',1,'S2b',51.5,131)]),
 '928':([77.9,-15,47.5,-76,9,1],[('0',1,'cr',298.5,217.8),('C1i',1,'S2b',281,201.5),('C1i',-1,'S2b',316,209.5),('C1o',-1,'S2b',324,211.7),('C1o',-1,'I1',323.5,238),('R1i',-1,'S2b',349,219),('Q1',-1,'B',400,281),('Q1',-1,'K',398.5,196.5),('P2o',1,'I1',62.5,197),('P2i',1,'I1',101,206),('Q1',1,'K',45,57),('P1o',1,'I1',167,217),('Ac',1,'cA',138,186.5),('Ac',-1,'cA',377.5,235)])}
fr=list(P)
def res(q,full=0):
    R=[];D=[]
    for k,f in enumerate(fr):
        c=q[6*k:6*k+6]; p,_=v.project(np.array([[XW,YC+s*U[a],Z[z]] for a,s,z,_,_ in P[f][1]]),[*c[:5],55.5,c[5]],v.K1); e=p-np.array([a[3:] for a in P[f][1]]); R.append(e.ravel()); R.append([(c[2]-47.55)*8]); D+=[(f,)+P[f][1][i][:3]+tuple(np.round(e[i],1)) for i in range(len(e))]
    return D if full else np.concatenate(R)
r=least_squares(res,np.concatenate([P[f][0] for f in fr]),loss='soft_l1'); print(r.cost,np.round(r.x.reshape(-1,6),2)); print(res(r.x,1))
C={f:[*map(float,r.x[6*k:6*k+5]),55.5,float(r.x[6*k+5])] for k,f in enumerate(fr)}; json.dump(C,open('ba_w.json','w'))
def ray(s,u,w):
    cam=C[s]; f=v.focal(55.5); d=np.array([(u-320)/f,(w-180)/f]); q=d.copy()
    for _ in range(12): r2=(q**2).sum(); q=d/(1+v.K1*r2+v.K2*r2*r2)
    r=np.array([q[0],q[1],1])@v.basis(cam[3],cam[4],cam[6]); return np.array(cam[:3]),r/np.linalg.norm(r)
def meet(a,b):
    (p,d),(q,e)=ray(*a),ray(*b); A=np.stack([d,-e],1); t=np.linalg.lstsq(A,q-p,rcond=None)[0]; x,y=p+d*t[0],q+e*t[1]; return np.round((x+y)/2,2),round(float(np.linalg.norm(x-y)),2)
def atx(o,x): p,d=ray(*o); return np.round(p+d*(x-p[0])/d[0],2)
print('globes',meet(('924',72,191.5),('928',299.5,253)),meet(('924',128,199.3),('928',345.5,258)))
for s,n,so,gn,gs in (('924',(69,235),(126,235),(72,191.5),(128,199.3)),('928',(299,294.5),(346.5,292),(299.5,253),(345.5,258))):
    for x in (94,95,96,97,98): a,b_,c,d=[atx((s,*q),x) for q in (n,so,gn,gs)]; print(s,x,'N',a[1:],c[1:],'S',b_[1:],d[1:],'mid',round((c[1]+d[1])/2,2))
for q in (('924',56.5,227),('924',84,233),('928',287,288),('928',307,292.5),('924',60,168),('924',88,173)): print(q,atx(q,XW))
