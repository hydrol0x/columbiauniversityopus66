import json,numpy as np,sys
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/st'); import stublib; from sculptlib import *; import alma_head as a; from scipy.optimize import least_squares
M=json.load(open('cams.json')); L=dict(part=(0,90,183),eL=(-31,88,102),eR=(31,88,102),sub=(0,99.5,57.5),mouth=(0,101.5,37.5),cL=(-26,85.5,38),cR=(26,85.5,38))
D={'feb21248':dict(part=(434,218),eL=(367,379),eR=(502,382),sub=(434,480),mouth=(433,522),cL=(370,535),cR=(490,535)),'kid206':dict(part=(463,233),eL=(374,396),eR=(506,402),sub=(445,476),mouth=(435,530)),'tour256':dict(part=(465,201),eL=(370,379),eR=(542,385),sub=(450,499),mouth=(456,549),cL=(398,540),cR=(519,542)),'tour240':dict(eL=(337,397),eR=(519,397),sub=(425,495),mouth=(424,549))}
EX={'feb21248':(197,659,308,549),'kid206':(214,701,326,581),'tour256':(200,700,307,567),'tour240':(155,640,266,534)}; XP=[(-103,0,125),(103,0,125),(-54,-8,-30),(54,-8,-30)]
for k in L:
    if k[0]=='e': L[k]=(L[k][0],88,105)
def res(q,full=0):
    R=rot((0,0,1),q[4])@rot((0,1,0),q[5])@rot((1,0,0),q[3]); r=[]
    for i,(v,d) in enumerate(D.items()):
        m=np.array(M[v])
        for k,p in d.items(): x,f,z=L[k]; w=R@(q[6]*V(x,-f,z))+q[:3]; h=m@np.r_[w,1]; e=h[:2]/h[2]-np.array(p)+q[7+2*i:9+2*i]; r.append(e); full and print(v,k,np.round(e))
        for (x,f,z),p in zip(XP,EX[v]): w=R@(q[6]*V(x,-f,z))+q[:3]; h=m@np.r_[w,1]; e=h[0]/h[2]-p+q[7+2*i]; r.append([e]); full and print(v,'edge',x,round(e))
    return np.concatenate(r+[[(q[6]-.0015)*2e4,q[3]*.5,q[5]*1.5],q[7:]*.35])
r=least_squares(res,np.r_[0,1.58,2.4,0,0,0,.0015,np.zeros(8)],loss='soft_l1',f_scale=6,x_scale=np.r_[.1,.1,.1,10,10,10,.0003,np.full(8,10.)]); print(np.round(r.x,5),r.cost); res(r.x,1)
