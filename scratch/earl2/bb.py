from pnp import *
A,B,BP=6.36,8.35,8.60
pr=dict(xp=(3.2,.15),rp=(.95,.15),rm=(1.22,.15),hw=(.62,.1),hm=(.82,.1),PV=(5.15,.06),X2=(6.9,.4),X3=(8.6,.5),Y3=(6.6,.3),X1=(9.03,.1),xw=(-10.6,.3),sw=(.79,.1),lw=(.87,.1),W=(-12.57,.04),xe1=(11.2,.5),se=(.8,.1),le=(.87,.1),xe2=(15.2,.5),tw=(.58,.1),E=(17.82,.04),A=(6.36,.08),B=(8.35,.06),BP=(8.6,.05),ra=(1.55,.2),rb=(1.4,.2),rd=(.10,.03))
names=list(pr); prv=np.array([pr[k][0] for k in names]); sg=np.array([pr[k][1] for k in names])
O14=[]; O8=[]
class D: pass
def mk(L,s):
    def o(fx,fy,z,u,v): L.append((fx,fy,z,u,v))
    return o
o=mk(O14,1); n=lambda d:d.BP-d.rd+.085; l=lambda d:d.BP-d.rd+.022; r=lambda d:d.BP-d.rd
o(lambda d:d.xp+d.rp,n,55.24,1823,416); o(lambda d:d.xp-d.rp,n,55.24,2011,421); o(lambda d:d.xp+d.rp,n,54.99,1823.5,438); o(lambda d:d.xp-d.rp,n,54.99,2011,444)
o(lambda d:d.rm,n,55.24,2096,424); o(lambda d:-d.rm,n,55.24,2320,431); o(lambda d:-d.xp+d.rp,n,55.24,2401.5,434); o(lambda d:-d.xp-d.rp,n,55.24,2569,436.5)
o(lambda d:d.xp+d.rp,l,53.67,1830,568.5); o(lambda d:d.xp-d.rp,l,53.67,2017.5,572); o(lambda d:d.xp+d.rp,l,53.38,1831,601); o(lambda d:d.xp-d.rp,l,53.38,2018,602.5)
o(lambda d:-d.rm,l,53.67,2326.5,575); o(lambda d:-d.xp-d.rp,l,53.67,2575,578.5); o(lambda d:d.xp+d.rp,n,50.24,1845,911); o(lambda d:d.xp-d.rp,n,50.24,2034,906)
o(lambda d:d.xp+d.hw,r,50.24,1880,None); o(lambda d:d.xp-d.hw,r,50.24,1986.5,None); o(lambda d:d.xp+d.hw,r,55.24,1855,None); o(lambda d:d.xp-d.hw,r,55.24,1963,None)
o(lambda d:d.hm,r,50.24,2151,None); o(lambda d:-d.hm,r,50.24,2298,None); o(lambda d:-d.xp+d.hw,r,55.24,2430,None); o(lambda d:-d.xp-d.hw,r,55.24,2520,None)
o(lambda d:d.PV,lambda d:d.BP,55.24,1730,None); o(lambda d:d.PV,lambda d:d.BP,53.67,1739,None); o(lambda d:-d.X2,lambda d:d.B+.02,58.57,2740,145)
a=lambda d:d.A-.04; a2=lambda d:d.A-.08
o(lambda d:d.xw+d.sw,a,55.24,2879,500); o(lambda d:d.xw-d.sw,a,55.24,2993.5,501.5); o(lambda d:d.xw+d.lw,a2,58.31,2851.5,247.5); o(lambda d:d.xw-d.lw,a2,58.31,2980,251.5); o(lambda d:d.W,lambda d:d.A,54.66,3099,None)
o(lambda d:d.xe1+d.se,a,55.24,1052,457); o(lambda d:d.xe1-d.se,a,55.24,1212,463); o(lambda d:d.xe1-d.le,a2,53.68,1229,612); o(lambda d:d.xe2+d.le,a2,58.31,592,130); o(lambda d:d.xe2-d.le,a2,58.31,789,138)
o(lambda d:d.xp+d.tw,lambda d:d.BP-d.rd+.028,54.66,1864,476); o(lambda d:d.xp-d.tw,lambda d:d.BP-d.rd+.028,54.66,1976,479)
o(lambda d:-d.X3,lambda d:d.Y3+.02,58.57,2767.5,209); o(lambda d:-d.X1,lambda d:d.Y3+.02,59.35,2795.5,148)
o(lambda d:d.X2,lambda d:d.B,58.57,1562,42)
o(lambda d:d.X1,lambda d:d.Y3+.02,58.57,1355,65); o(lambda d:d.X3,lambda d:d.Y3+.02,58.57,1412,69)
o=mk(O8,-1); m=lambda f:(lambda d:-f(d))
sn=m(n); sa=m(a); sa2=m(a2)
o(lambda d:-d.X2,m(lambda d:d.B),62,0,None) if 0 else None
o(lambda d:d.X2,m(lambda d:d.B+.02),58.57,1780,540); o(lambda d:d.X3,m(lambda d:d.Y3+.02),58.57,1980,552); o(lambda d:d.X1,m(lambda d:d.Y3+.02),58.57,2014,555); o(lambda d:d.X1,m(lambda d:d.A+.02),58.57,2030,555)
o(lambda d:d.PV,m(lambda d:d.BP),57.0,1646,None); o(lambda d:d.PV,m(lambda d:d.B),57.0,1654,None)
o(lambda d:d.xe1-d.se,sa,55.24,2158.5,859); o(lambda d:d.xe1+d.se,sa,55.24,2295,850); o(lambda d:d.xe2-d.se,sa,55.24,2513.5,838.5); o(lambda d:d.xe2+d.se,sa,55.24,2659,834)
o(lambda d:d.xe1-d.le,sa2,58.31,2150,574); o(lambda d:d.xe1+d.le,sa2,58.31,2301.5,566); o(lambda d:d.xe2-d.le,sa2,58.31,2502.5,552); o(lambda d:d.xe2+d.le,sa2,58.31,2665,539)
o(lambda d:d.xe1-d.ra,m(lambda d:d.A),57.0,2090,None); o(lambda d:d.xe1+d.rb,m(lambda d:d.A),57.0,2359,None); o(lambda d:d.xe2-d.ra,m(lambda d:d.A),57.0,2440,None); o(lambda d:d.xe2+d.rb,m(lambda d:d.A),57.0,2727,None); o(lambda d:d.E,m(lambda d:d.A),57.0,2817,None)
o(lambda d:-d.xp-d.rp,sn,55.24,931.4,897); o(lambda d:-d.xp+d.rp,sn,55.24,1076.6,890.3); o(lambda d:-d.rm,sn,55.24,1147.4,885.7); o(lambda d:d.rm,sn,55.24,1338,876); o(lambda d:d.xp-d.rp,sn,55.24,1411.4,870); o(lambda d:d.xp+d.rp,sn,55.24,1569.7,861)
o(lambda d:-d.PV,m(lambda d:d.BP),56.5,771,None)
o(lambda d:d.xe1-d.se,sa,50.24,2161.4,1320.5); o(lambda d:d.xe1+d.se,sa,50.24,2299,1320.5); o(lambda d:d.xe2-d.se,sa,50.24,2521,1315.7); o(lambda d:d.xe2+d.se,sa,50.24,2667.7,1312.6)
def pred(O,c,k,d):
    P=np.array([[fx(d)+XC,fy(d)+YC,z] for fx,fy,z,_,_ in O]); uv,_=v.project(P,c); f=v.focal(c[5]); nn=(uv-[v.W/2,v.H/2])/f; r2=(nn**2).sum(1,keepdims=True); return nn*(1+k*r2)*f+[v.W/2,v.H/2]
def mkd(x): d=D(); [setattr(d,k,q) for k,q in zip(names,x)]; return d
def err(O,uv): return np.array([[uv[i,0]-O[i][3],0 if O[i][4] is None else uv[i,1]-O[i][4]] for i in range(len(O))])
def res(p,full=False):
    c1=[*p[:3],p[3],p[4],p[6],p[5]]; c2=[*p[8:11],p[11],p[12],p[14],p[13]]; d=mkd(p[16:]); e1=err(O14,pred(O14,c1,p[7],d)); e2=err(O8,pred(O8,c2,p[15],d))
    if full: return e1,e2
    return np.concatenate([e1.ravel()/2.5,e2.ravel()/3,(p[16:]-prv)/sg,[(p[6]-36.6)/.7,p[7]/.02,(p[14]-18.6)/.5,p[15]/.03]])
if __name__=='__main__':
    best=None
    for yaw in (110,120,130):
        p0=np.r_[[-76,37,47.5,-105,4,2,36.6,0],[-62,-55,47.5,yaw,8,0,18.6,0],prv]; r=least_squares(res,p0,loss='soft_l1',x_scale=np.r_[[1]*7,.01,[1]*7,.01,[.1]*len(names)]); 
        if best is None or r.cost<best.cost: best=r
    p=best.x; e1,e2=res(p,True); c1=[*map(float,p[:5]),float(p[6]),float(p[5])]; c2=[*map(float,p[8:13]),float(p[14]),float(p[13])]
    print('14',np.round(c1,3),'k',round(p[7],4),'rms',np.sqrt((e1**2).mean())); print('08',np.round(c2,3),'k',round(p[15],4),'rms',np.sqrt((e2**2).mean()))
    for k,a_,b_ in zip(names,p[16:],prv): print(f'{k} {a_:.3f} ({b_})',end='; ')
    print(); print(np.round(e1,1).tolist()); print(np.round(e2,1).tolist()); json.dump({'14':c1,'k14':float(p[7]),'08':c2,'k08':float(p[15]),'dims':dict(zip(names,map(float,p[16:])))},open('bb.json','w'))
