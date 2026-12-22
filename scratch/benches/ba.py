import math,numpy as np; from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as Ro
Q0=dict(L=2.4,D=.6,H=.44,s=1.5,t=.2,d=.55)
def P(k,q):
    L,D,H,s,t,d=[q[a] for a in('L','D','H','s','t','d')]; a,b=k[0],k[1:]
    if a=='T': return [L/2*(-1 if 'l' in b else 1), D/2*(-1 if 'f' in b else 1), H-.012]
    x=(-s/2 if a=='L' else s/2 if a=='R' else 0); return [x+t/2*(-1 if 'l' in b else 1), d/2*(-1 if 'f' in b else 1), 0]
f55=1080/math.tan(math.radians(55.5/2)); f58=1080/math.tan(math.radians(29))
def T(o,k,**p): return {a:(o[0]+x/k,o[1]+y/k) for a,(x,y) in p.items()}
V={ # name: (f, k1, free f, points, camera direction guess: position of the camera in bench coordinates)
'tour1288':(f55,0,0,dict(Tfl=(500.9,1555.4),Tbl=(346,1527),Tfr=(1128.6,1482),Tbr=(988.8,1466.8),Lfl=(604.2,1705.6),Lfr=(668,1698.5),Lbl=(463,1682),Rfl=(1023,1631),Rfr=(1060.8,1624),Rbl=(887,1617)),(-4,-6,1.6)),
'tour276':(f55,0,0,dict(Tfl=(1513.8,1474.1),Tbl=(1446.9,1453.5),Tbr=(1913.6,1446),Lfl=(1579,1579.8),Lfr=(1622,1578),Lbl=(1518.7,1564.5),Rfl=(1866.9,1564),Rfr=(1904,1562.8),Rbl=(1807.5,1551.4)),(-4,-8,1.6)),
'tour440':(f55,0,0,dict(Tfl=(1244.3,1792.3),Tbl=(1260,1748.6),Tfr=(2124.8,1757),Tbr=(2036,1722.3),Lfl=(1381,1988.6),Lfr=(1459,1979),Rfl=(1946.9,1957),Rfr=(2015,1945),Rbl=(1881,1910.7)),(-1,-5,1.6)),
'tour804':(f55,0,0,dict(Tfl=(1863,1886.6),Tbl=(1882.9,1858.9),Tfr=(2471.7,1897.6),Tbr=(2441.5,1866.3),Lfl=(1936.7,2015.5),Lfr=(1986.4,2018.5),Rfl=(2319.9,2021),Rfr=(2372,2022.9)),(0,-8,1.6)),
'oct1912':(2700,0,1,T((1337,1222.4),1.25,Tfl=(457,280),Tbl=(133,262),Tfr=(819,130),Tbr=(560,113),Lfl=(497,484),Lfr=(527,466),Lbl=(197,470),Rfl=(742,345),Rfr=(768,330)),(-5,-2,1.6)),
'kid360':(f58,-.161,0,T((2500,1486.4),1.696,Tfr=(370,256),Tbr=(830,226),Tfl=(117,56),Tbl=(435,43),Rfr=(378,549),Rfl=(348,511),Rbr=(795,521),Lfr=(180,326),Lfl=(153,304)),(5,-2,1.6))}
N=list(V); K=[k for k in Q0 if k!='H']      # H fixed to 1 unit of scale here
def cam0(v):
    f,k1,ff,p,c=V[v]; c=np.array(c,float); z=-c+[0,0,.3]; z/=np.linalg.norm(z); x=np.cross(z,[0,0,1]); x/=np.linalg.norm(x); y=np.cross(z,x)
    R=np.stack([x,y,z]); u=np.mean(list(p.values()),0)      # turn so that the bench centre falls on the observed pixels
    a=math.atan2(u[0]-1920,f); b=math.atan2(u[1]-1080,f); R=Ro.from_euler('xy',[-b,a]).as_matrix()@R; return np.concatenate([Ro.from_matrix(R).as_rotvec(),c,[1.]])
def unpack(x): return dict(zip(K,x[:len(K)]),H=Q0['H']),x[len(K):].reshape(len(N),7)
def resid(x,out=False):
    q,Cv=unpack(x); R=[]
    for n,c in zip(N,Cv):
        f,k1,ff,p,_=V[n]; A=np.array([P(k,q) for k in p]); X=(A-c[3:6])@Ro.from_rotvec(c[:3]).as_matrix().T; xy=X[:,:2]/np.maximum(X[:,2:],.1); r2=(xy**2).sum(1,keepdims=True); uv=xy*(1+k1*r2)*f*c[6]+[1920,1080]; e=uv-np.array(list(p.values())); R.append(e if out else np.concatenate([e.ravel()/2,[(c[6]-1)*(5 if ff else 400)]]))
    return R if out else np.concatenate(R)
x=np.concatenate([[Q0[k] for k in K]]+[cam0(n) for n in N]); r=least_squares(resid,x,loss='soft_l1',max_nfev=2000); q,C=unpack(r.x)
print({k:round(v,3) for k,v in q.items()}); 
for n,e,c in zip(N,resid(r.x,True),C): print(n,'cam',c[3:6].round(2),'f x%.3f'%c[6],'max err',np.abs(e).max().round(1),'rms',np.sqrt((e**2).mean()).round(1),dict(zip(V[n][3],np.abs(e).max(1).round(1))))
