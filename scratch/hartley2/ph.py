import numpy as np, json
from scipy.optimize import least_squares
from warpb import basis
Zc=[62.07+1.67/2,58.90+1.77/2,55.79+1.87/2,52.80+1.88/2,49.77+1.93/2]
C={-235.33:(467,[242,417,593,775,957]),-232.40:(556,[307,476,648,815,988]),-230.46:(609,[350,513,677,845,1008]),-227.53:(685,[404,557,720,878,1032]),-224.34:(754,[461,615,767,915,1060]),-221.45:(820,[515,660,802,945,1090]),-219.27:(862,[541,684,827,963,1105]),-216.32:(916,[582,718]),-213.37:(970,[619])}
P=[];U=[]
for y,(X,Y) in C.items():
    for k,v in enumerate(Y): P.append((117.25,y,Zc[k])); U.append((310+X/8,v/8))
P=np.array(P);U=np.array(U)
def pj(t,P=P): d=(np.atleast_2d(P)-t[:3])@basis(t[3],t[4],t[5]).T; return d[:,:2]/d[:,2:]*t[6]+[512,317.5]
def run(F0,fix=False):
    t0=np.array([133,-290,41.,110,5,0,F0]); sd=np.array([20,40,1.5,30,15,5,1 if fix else 500])
    r=least_squares(lambda t: np.concatenate([(pj(t)-U).ravel()/1.,(t-t0)/sd*.3]),t0,loss='soft_l1'); e=pj(r.x)-U; return r.x,e
if __name__=='__main__':
    for F0 in (600,750,900): t,e=run(F0); print(np.round(t,2),'rms',np.sqrt((e**2).mean()).round(3))
    print(np.round(e.reshape(-1,2),1).tolist()); np.save('ph.npy',t)
