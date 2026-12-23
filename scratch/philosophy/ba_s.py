import sys,json,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
from scipy.optimize import least_squares
XC=108.85; YS=-61.95
Z=dict(S2t=54.38,S2b=54.03,I1=51.53,I0=51.27,B=47.5)
# u name, sign (+ east), z, px, py
P={'1204':([116.9,-65.5,49.8,179,3.5,.4],[('A',-1,'I1',458,147),('A',-1,'I0',458,157.5),('Pi',-1,'I1',445,152),('Pi',-1,'I0',446,161),('Pi',-1,'S2b',443,82),('Po',-1,'S2b',431,97),('Po',-1,'I1',431.5,159),('Q0',-1,'S2b',415,109),('Q0',-1,'I1',413.5,165),
  ('A',1,'I1',530,117.5),('A',1,'I0',530.5,132),('Pi',1,'I1',573.5,99.5),('Pi',1,'I0',576,116),('Po',1,'I1',623,79),('Po',1,'I0',625,97.5),('Pi',-1,'B',446.5,272),('A',-1,'B',459,279.5)]),
'1208':([112.1,-65.3,48.2,174,6,.6],[('Pi',-1,'I1',470,65),('Pi',-1,'I0',471,77),('A',-1,'I1',503,38),('A',-1,'I0',504.5,54),('A',-1,'B',514,253),('Po',-1,'I1',447,87.5)])}
U0=dict(Po=3.6,Pi=2.5,Q0=7.5); W_=dict(Q1=8.8,A=1.85)
fr=list(P); un=list(U0)
def res(q,full=0):
    C={f:q[6*k:6*k+6] for k,f in enumerate(fr)}; U=dict(zip(un,q[6*len(fr):])); U.update(W_); R=[];D=[]
    for f in fr:
        X=np.array([[XC+s*U[a],YS-.08,Z[z]] for a,s,z,_,_ in P[f][1]]); T=np.array([p[3:] for p in P[f][1]]); c=C[f]; p,_=v.project(X,[*c[:5],55.5,c[5]],v.K1); e=p-T; R.append(e.ravel()); D+=[(f,)+P[f][1][k][:3]+tuple(np.round(e[k],1)) for k in range(len(T))]
        co,_=v.project(np.array([[XC-8.8,YS,55.],[XC-8.8,YS,52.]]),[*c[:5],55.5,c[5]],v.K1)
        if f=='1204': R.append(np.array([co[0][0]-404,co[1][0]-404.5]))
    return (C,U,D) if full else np.concatenate(R)
q0=np.concatenate([P[f][0] for f in fr]+[list(U0.values())]); r=least_squares(res,q0,loss='soft_l1',x_scale=np.maximum(1,abs(q0)*.05)); C,U,D=res(r.x,1); print(r.cost,{k:np.round(c,2) for k,c in C.items()},U); print(D)
json.dump({f:[*map(float,C[f][:5]),55.5,float(C[f][5])] for f in fr},open('ba_s.json','w'))
sys.argv=['x']; exec(open('ort.py').read().split("if __name__")[0]); k=json.load(open('ba_s.json'))
cv2.imwrite('o4.jpg',ort('1204','S',-9.2,6.5,46,60,75,c=k['1204'],gam=.6)); cv2.imwrite('o5.jpg',ort('1208','S',-9.2,3,45,56,90,c=k['1208'],gam=.6))
