import numpy as np,json
from orth import v,pose
from pnp import rayw
from scipy.optimize import least_squares
def tri(obs):
    cams={s:pose(s) for s in obs}; 
    def res(X): return np.concatenate([(v.project(X[None],cams[s],v.K1)[0][0]-np.array(uv)) for s,uv in obs.items()])
    s=least_squares(res,np.array([0,53,48.]),loss='soft_l1',f_scale=1.5); r=res(s.x).reshape(-1,2); return s.x,np.linalg.norm(r,axis=1)
F={'P1':{372:(184.5,215.5),374:(303.5,206.5),380:(160,294.5),382:(479.5,215)},'P2':{372:(207.5,214),374:(321.5,205),380:(189,293.5),382:(512,213)},'P3':{372:(208.5,232.5),374:(325,222.5),380:(195,322),382:(525,244)},'P4':{372:(187.5,235.5),374:(305,224.5),380:(165.5,327),382:(497.5,250)},
'Q1':{372:(199,197),374:(306,185.5),380:(142.5,259.5),382:(438.5,185)},'Q2':{372:(202,213),374:(310,203),380:(146,285),382:(447.5,211)},'Q3':{372:(178,210),374:(288.5,199),380:(124.5,280),382:(430,205)},
'A':{372:(136.5,205),374:(248,195),380:(43,261.5),382:(354,203)},'K':{372:(160,218),374:(271,209.5),380:(80,292),382:(388,223)},'C':{372:(128,214),374:(239.5,205),380:(17,300),382:(331,229)},
'Hw':{372:(130,242),374:(243,233),380:(12,334),382:(336,264)}}
if __name__=='__main__':
    R={}
    for k,o in F.items(): X,e=tri(o); R[k]=X; print(k,np.round(X,2),'err px',np.round(e,1))
    d=lambda a,b:round(float(np.linalg.norm(R[a]-R[b])),2)
    print('P sides',d('P1','P2'),d('P2','P3'),d('P3','P4'),d('P4','P1'),'diag',d('P1','P3'),d('P2','P4')); n=np.cross(R['P2']-R['P1'],R['P4']-R['P1']); print('normal',np.round(n/np.linalg.norm(n),2)); print('Q',d('Q1','Q2'),d('Q1','Q3'),d('Q2','Q3'),'A-K',d('A','K'),'A-C',d('A','C'),'A..P2',d('A','P2'))
