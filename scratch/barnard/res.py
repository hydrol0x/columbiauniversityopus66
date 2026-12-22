import json,numpy as np
from scipy.optimize import least_squares
from ba import proj,O
C=json.load(open('cams_keep.json')); B={'L4':-2,'L3':-3,'L2':-4,'L1':-5,'C1':-1,'C2':0,'C3':1,'R1':2,'R2':3,'R3':4,'R4':5}
def off(n,b1,b0): s=1 if n>=0 else -1; n=abs(n); return s*(n*b1 if n<=2 else 2*b1+(n-2)*b0)
def ev(p,pr=0):
    X,Yc,b1,b0,z,cx,oc,cz=p; R=[]
    for f,o in O.items():
        D=[]
        for k,(u,v) in o.items():
            if k[0]=='h' and k[1:] in B: P=(X,Yc+off(B[k[1:]],b1,b0),z)
            elif k in('CL','CR'): P=(cx,Yc+(oc if k=='CR' else -oc),cz)
            else: continue
            q=proj([P],np.array(C[f]))[0]*4; D.append((k,float(round(q[0]-u,1)),float(round(q[1]-v,1)))); R+=[q[0]-u,q[1]-v]
        if pr: print(f,'median',np.round(np.median([np.hypot(a,b) for _,a,b in D]),1),D)
        pass
    return np.array(R)
m=[-186.0,.6,4.92,3.52,61.15,-185.12,24.23,63.2]; ev(m,1)
q=least_squares(ev,m,loss='soft_l1',f_scale=4,x_scale=[1,.1,.1,.1,.1,1,.1,.1],max_nfev=60); print(np.round(q.x,2)); ev(q.x,1)
