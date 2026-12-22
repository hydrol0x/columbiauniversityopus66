import numpy as np; from scipy.optimize import least_squares
from px import *
P=dict(leg0=[(654,524,1772),(652,614,1628),(656,675,1953)],leg1=[(654,1092,1794),(652,1027,1640),(656,1463,1931)],leg2=[(654,1666,1907),(652,1399,1712),(656,2296,2014)],leg3=[(654,2213,2157),(652,1647,1889)],topL=[(654,566,1293),(652,648,1264),(656,663,1305)],topR=[(654,2705,1341),(652,2014,1298)],seatR=[(654,2292,1872),(652,1689,1652)],seatL=[(654,513,1543),(652,606,1455),(656,651,1672)])
v.FOV,v.K1,v.K2=58,-.161,0; S=(652,654,656)
def pts(q):
    Rl,da,Rb,Hb,e,Rs,es=q; pt=lambda R,a,z:np.array([R*math.sin(a),R*math.cos(a)-Rl,z]); o={}     # concave side towards -y, left = -x as seen from the front
    for i in range(4): o['leg%d'%i]=pt(Rl,(i-1.5)*da,0)
    o['topL']=pt(Rb,-(1.5*da+e),Hb); o['topR']=pt(Rb,1.5*da+e,Hb); o['seatL']=pt(Rs,-(1.5*da+es),.45); o['seatR']=pt(Rs,1.5*da+es,.45); return o
def res(x,out=False):
    o=pts(x[:7]); R=[]
    for i,s in enumerate(S):
        c=x[7+6*i:13+6*i]; cam=[c[0],c[1],c[2],c[3],c[4],58.,c[5]]
        for n,l in P.items():
            for (a,u,w) in l:
                if a==s: uv,d=v.project(np.array([o[n]]),np.array(cam),v.K1); R.append(uv[0]-[u,w] if d[0]>.1 else [3000,3000])
    R=np.array(R); return R if out else np.concatenate([R.ravel()/6,[(x[0]-5)*.02]])
best=None
for R0 in(3.5,5,8):
    for yw in(70,90,110):
        x0=[R0,2/R0,R0+.45,.85,.05,R0-.05,.05]
        for s,cx in zip(S,(-.8,-1.,-1.)): x0+=[cx+(90-yw)*.05,-3.5,1.55,yw,-8,0]
        try: r=least_squares(res,x0,loss='soft_l1',max_nfev=400)
        except Exception as e: continue
        if best is None or r.cost<best.cost: best=r
print(best.cost,np.round(best.x[:7],3)); print(np.round(best.x[7:].reshape(-1,6),2)); print(np.round(res(best.x,True),0).tolist())
R,da=best.x[:2]; print('chord',2*R*math.sin(1.5*da),'leg spacing',R*da)
