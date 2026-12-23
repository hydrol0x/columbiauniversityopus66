from pnp import *
pr=dict(xp=(3.2,.2),rp=(.95,.2),rm=(1.22,.2),hw=(.6,.1),hm=(.82,.1),PV=(5.15,.1),X2=(6.9,.5),X3=(8.3,.8),Y3=(6.6,.4),X1=(8.9,.5),s2=(.5,.3),xw=(-10.6,.3),sw=(.79,.1),lw=(.87,.1),W=(-12.57,.05),xe1=(11.2,.5),se=(.8,.1),le=(.87,.1),xe2=(15.2,.5),tw=(.58,.1),E=(17.6,.5),A=(6.36,.3),B=(8.35,.2),BP=(8.6,.1),ra=(1.55,.2),rb=(1.4,.2),rd=(.10,.03),CX=(19.17,.3),CY=(4.64,.2),PX=(19.62,.05),PY=(5.137,.15),E1=(17.6,.5),
 zs1=(50.24,.12),zh1=(53.38,.12),zl1=(53.67,.12),zt=(54.66,.12),zs2=(55.24,.01),zh2=(58.04,.12),zl2=(58.31,.12),za=(58.57,.15),zt2=(59.35,.15))
names=list(pr); prv=np.array([pr[k][0] for k in names]); sg=np.array([pr[k][1] for k in names])
class D: pass
def mkd(x):
    d=D(); [setattr(d,k,q) for k,q in zip(names,x)]; return d
cams={'14':([-76,37,47.5,-105,4,36.6,2],(8,8,1.5,20,8,.7,4),(4096,1856)),'08':([-55,-60,48,115,6,18.5,0],(12,12,1.5,20,8,.5,4),(4096,1856)),
 '290':([-55.023,-10.524,55.781,142.857,.686,39.3,1.61],(2,2,1.5,3,2,.8,1.5),(3840,2160)),'294':([-55.152,13.477,60.142,-142.296,.63,39.3,1.277],(2,2,1.5,3,2,.8,1.5),(3840,2160)),'300':([-35.144,33.222,75.184,-141.265,-13.764,39.3,1.911],(2,2,1.5,3,2,.8,1.5),(3840,2160))}
O={k:[] for k in cams}
def ob(k,fx,fy,fz,u,vv=None,w=1.): O[k].append((eval('lambda d:'+fx),eval('lambda d:'+fy),eval('lambda d:'+(fz if isinstance(fz,str) else repr(fz))),u,vv,w,fx+'|'+fy+'|'+str(fz)))
n='d.BP-d.rd+.085'; l='d.BP-d.rd+.022'; r='d.BP-d.rd'; a='d.A-d.rd*0-.02+.0'; 
a='d.A-d.rd+.06'; a2='d.A-d.rd+.02'
P='14'
ob(P,'d.xp+d.rp',n,'d.zs2',1823,416); ob(P,'d.xp-d.rp',n,'d.zs2',2011,421); ob(P,'d.xp+d.rp',n,'d.zs2-.25',1823.5,438); ob(P,'d.xp-d.rp',n,'d.zs2-.25',2011,444)
ob(P,'d.rm',n,'d.zs2',2096,424); ob(P,'-d.rm',n,'d.zs2',2320,431); ob(P,'-d.xp+d.rp',n,'d.zs2',2401.5,434); ob(P,'-d.xp-d.rp',n,'d.zs2',2569,436.5)
ob(P,'d.xp+d.rp',l,'d.zl1',1830,568.5); ob(P,'d.xp-d.rp',l,'d.zl1',2017.5,572); ob(P,'d.xp+d.rp',l,'d.zh1',1831,601); ob(P,'d.xp-d.rp',l,'d.zh1',2018,602.5)
ob(P,'-d.rm',l,'d.zl1',2326.5,575); ob(P,'-d.xp-d.rp',l,'d.zl1',2575,578.5); ob(P,'d.xp+d.rp',n,'d.zs1',1845,911); ob(P,'d.xp-d.rp',n,'d.zs1',2034,906)
ob(P,'d.xp+d.hw',r,'d.zs1',1880); ob(P,'d.xp-d.hw',r,'d.zs1',1986.5); ob(P,'d.xp+d.hw',r,'d.zs2',1855); ob(P,'d.xp-d.hw',r,'d.zs2',1963)
ob(P,'d.hm',r,'d.zs1',2151); ob(P,'-d.hm',r,'d.zs1',2298); ob(P,'-d.xp+d.hw',r,'d.zs2',2430); ob(P,'-d.xp-d.hw',r,'d.zs2',2520)
ob(P,'d.PV','d.BP','d.zs2',1730); ob(P,'d.PV','d.BP','d.zl1',1739); ob(P,'-d.X2','d.B+.02','d.za',2740,145)
ob(P,'d.xw+d.sw',a,'d.zs2',2879,500); ob(P,'d.xw-d.sw',a,'d.zs2',2993.5,501.5); ob(P,'d.xw+d.lw',a2,'d.zl2',2851.5,247.5); ob(P,'d.xw-d.lw',a2,'d.zl2',2980,251.5); ob(P,'d.W','d.A','d.zt',3099)
ob(P,'d.xe1+d.se',a,'d.zs2',1052,457); ob(P,'d.xe1-d.se',a,'d.zs2',1212,463); ob(P,'d.xe1-d.le',a2,'d.zl1',1229,612); ob(P,'d.xe2+d.le',a2,'d.zl2',592,130); ob(P,'d.xe2-d.le',a2,'d.zl2',789,138)
ob(P,'d.xp+d.tw','d.BP-d.rd+.028','d.zt',1864,476); ob(P,'d.xp-d.tw','d.BP-d.rd+.028','d.zt',1976,479)
ob(P,'-d.X3','d.Y3+.02','d.za',2767.5,209); ob(P,'-d.X1','d.Y3+.02','d.zt2',2795.5,148); ob(P,'d.X2','d.B','d.za',1562); ob(P,'d.X1','d.Y3+.02','d.za',1355); ob(P,'d.X3','d.Y3+.02','d.za',1416); ob(P,'d.E','d.A+.02','d.za',399,95)
P='08'
sn='-('+n+')'; sa='-('+a+')'; sa2='-('+a2+')'
ob(P,'d.X2','-d.B-.02','d.za',1780,540); ob(P,'d.X2','-d.B+d.s2-.02','d.za',1795); ob(P,'d.X3','-d.Y3-.02','d.za',1978,552); ob(P,'d.X1','-d.Y3-.02','d.za',2014,555); ob(P,'d.X1','-d.A-.02','d.za',2030,555)
ob(P,'d.PV','-d.BP',57.0,1646); ob(P,'d.PV','-d.B',57.0,1654)
ob(P,'d.xe1-d.se',sa,'d.zs2',2158.5,859); ob(P,'d.xe1+d.se',sa,'d.zs2',2295,850); ob(P,'d.xe2-d.se',sa,'d.zs2',2513.5,838.5); ob(P,'d.xe2+d.se',sa,'d.zs2',2659,834)
ob(P,'d.xe1-d.le',sa2,'d.zl2',2150,574); ob(P,'d.xe1+d.le',sa2,'d.zl2',2301.5,566); ob(P,'d.xe2-d.le',sa2,'d.zl2',2502.5,552); ob(P,'d.xe2+d.le',sa2,'d.zl2',2665,539)
ob(P,'d.xe1-d.ra','-d.A',57.0,2090); ob(P,'d.xe1+d.rb','-d.A',57.0,2359); ob(P,'d.xe2-d.ra','-d.A',57.0,2440); ob(P,'d.xe2+d.rb','-d.A',57.0,2727); ob(P,'d.E','-d.A',57.0,2817); ob(P,'d.E','-d.A-.02','d.za',2812)
ob(P,'-d.xp-d.rp',sn,'d.zs2',931.4,897); ob(P,'-d.xp+d.rp',sn,'d.zs2',1076.6,890.3); ob(P,'-d.rm',sn,'d.zs2',1147.4,885.7); ob(P,'d.rm',sn,'d.zs2',1338,876); ob(P,'d.xp-d.rp',sn,'d.zs2',1411.4,870); ob(P,'d.xp+d.rp',sn,'d.zs2',1569.7,861)
ob(P,'d.xe1-d.se',sa,'d.zs1',2161.4,1320.5); ob(P,'d.xe1+d.se',sa,'d.zs1',2299,1320.5); ob(P,'d.xe2-d.se',sa,'d.zs1',2521,1315.7); ob(P,'d.xe2+d.se',sa,'d.zs1',2667.7,1312.6)
ob(P,'d.CX','-d.CY',52.0,3000)
P='290'
ob(P,'d.X2','-d.B-.02','d.za',21,None,.0); ob(P,'d.PV','-d.B-.02','d.za',44.7,765.8,.3) if 0 else None
ob(P,'d.X2+.02','-d.B-.02','d.za',44.7,765.8); ob(P,'d.X2+.02','-d.B+d.s2','d.za',110.5,766.8); ob(P,'d.X3','-d.Y3-.02','d.za',397.4,747.4); ob(P,'d.X1+.02','-d.A-.02','d.za',466,737)
ob(P,'d.xe2-d.le',sa2,'d.zl2',706.8,687.9); ob(P,'d.xe2+d.le',sa2,'d.zl2',809.5,636.8); ob(P,'d.xe2-d.le',sa2,'d.zh2',710.5,724.7); ob(P,'d.xe2+d.le',sa2,'d.zh2',810.5,691)
ob(P,'d.xe1-d.le',sa2,'d.zl2',529,765.8); ob(P,'d.xe1+d.le',sa2,'d.zl2',599,730.5); ob(P,'d.xe1-d.le',sa2,'d.zh2',529,801.6); ob(P,'d.xe1+d.le',sa2,'d.zh2',600,773.7)
ob(P,'d.E','-d.A',58.05,901,643.7); ob(P,'d.E','-d.A','d.zs2-.4',918,1176,.0); ob(P,'d.CX','-d.CY',56.7,1369); ob(P,'d.CX','-d.CY',54.5,1384); ob(P,'d.xe2-d.ra','-d.A',57,655); ob(P,'d.xe1-d.ra','-d.A',56.5,492)
ob(P,'d.PX','-d.PY','d.za',1615,None,0)
P='294'
ob(P,'d.X2+.02','d.B+.02','d.za',3486,1286); ob(P,'d.X2+.02','d.B-d.s2','d.za',3423,1289); ob(P,'d.X3','d.Y3+.02','d.za',3158,1296); ob(P,'d.X1+.02','d.Y3+.02','d.za',3140,1299); ob(P,'d.X1','d.A+.02','d.za',3072,None)
ob(P,'d.xe1+d.le',a2,'d.zl2',2913,1369); ob(P,'d.xe1-d.le',a2,'d.zl2',3003,1343); ob(P,'d.xe1+d.le',a2,'d.zh2',2914,1404); ob(P,'d.xe1-d.le',a2,'d.zh2',3003,1380)
ob(P,'d.xe1+d.se',a,'d.zs2',2932,1817); ob(P,'d.xe1-d.se',a,'d.zs2',3012,1807); 
P='300'
def r5(k,p,q): return least_squares(lambda p_:q(p_),p)
def pred(k,c,kk,d):
    v.W,v.H=cams[k][2]; Q=np.array([[fx(d)+XC,fy(d)+YC,fz(d)] for fx,fy,fz,*_ in O[k]]); uv,_=v.project(Q,c); f=v.focal(c[5]); nn=(uv-[v.W/2,v.H/2])/f; r2=(nn**2).sum(1,keepdims=True); return nn*(1+kk*r2)*f+[v.W/2,v.H/2]
use=[k for k in cams if O[k]]
def res(p,full=False):
    d=mkd(p[8*len(use):]); out=[]; E={}
    for i,k in enumerate(use):
        c=p[8*i:8*i+7]; kk=p[8*i+7]; uv=pred(k,c,kk,d); e=np.array([[(uv[j,0]-o[3])*o[5],0 if o[4] is None else (uv[j,1]-o[4])*o[5]] for j,o in enumerate(O[k])]); E[k]=e; out+=[e.ravel()/3,(np.array(c)-cams[k][0])/cams[k][1],[kk/.015]]
    if full: return E
    return np.concatenate(out+[(p[8*len(use):]-prv)/sg])
if __name__=='__main__':
    p0=np.concatenate([np.r_[cams[k][0],0] for k in use]+[prv]); r_=least_squares(res,p0,loss='soft_l1',x_scale=np.concatenate([np.r_[[1]*7,.01] for _ in use]+[np.full(len(names),.1)]),max_nfev=400); p=r_.x; E=res(p,True); out={}
    for i,k in enumerate(use): print(k,np.round(p[8*i:8*i+8],3),'rms',round(float(np.sqrt((E[k]**2).mean())),2)); out[k]=list(map(float,p[8*i:8*i+7])); out['k'+k]=float(p[8*i+7])
    dd=dict(zip(names,p[8*len(use):])); print('; '.join(f'{k} {q:.3f} ({pr[k][0]})' for k,q in dd.items()))
    for k in use:
        for o,e in zip(O[k],E[k]):
            if abs(e).max()>4.5: print(k,o[6],np.round(e,1))
    out['dims']={k:float(q) for k,q in dd.items()}; json.dump(out,open('b4.json','w'))
