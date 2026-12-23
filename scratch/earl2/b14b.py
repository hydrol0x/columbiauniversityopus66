from pnp import *
A,B,BP=6.36,8.35,8.60
names=['xp','rp','rm','hw','hm','PV','X2','X1y','xw','sw','lw','W','xe1','se','le','xe2','tw','dA']; pr=[3.2,.89,1.2,.67,.82,5.15,7.04,6.36,-10.8,.77,.84,-12.57,11.42,.80,.87,15.5,.56,0.]
sg=[.15,.15,.15,.1,.1,.05,.05,.05,.03,.1,.1,.03,.03,.1,.1,.03,.1,.5]
# obs: (function of dims -> x, y, z, u, v or None)
n=BP-.10+.085; l=BP-.10+.022; r=BP-.10
O=[]
def o(f,y,z,u,v): O.append((f,y,z,u,v))
D=lambda k:names.index(k)
q={k:i for i,k in enumerate(names)}
o(lambda d:d[q['xp']]+d[q['rp']],n,55.24,1823,416); o(lambda d:d[q['xp']]-d[q['rp']],n,55.24,2011,421); o(lambda d:d[q['xp']]+d[q['rp']],n,54.99,1823.5,438); o(lambda d:d[q['xp']]-d[q['rp']],n,54.99,2011,444)
o(lambda d:d[q['rm']],n,55.24,2096,424); o(lambda d:-d[q['rm']],n,55.24,2320,431)
o(lambda d:-d[q['xp']]+d[q['rp']],n,55.24,2401.5,434); o(lambda d:-d[q['xp']]-d[q['rp']],n,55.24,2569,436.5)
o(lambda d:d[q['xp']]+d[q['rp']],l,53.67,1830,568.5); o(lambda d:d[q['xp']]-d[q['rp']],l,53.67,2017.5,572); o(lambda d:d[q['xp']]+d[q['rp']],l,53.38,1831,601); o(lambda d:d[q['xp']]-d[q['rp']],l,53.38,2018,602.5)
o(lambda d:-d[q['rm']],l,53.67,2326.5,575); o(lambda d:-d[q['xp']]-d[q['rp']],l,53.67,2575,578.5)
o(lambda d:d[q['xp']]+d[q['rp']],n,50.24,1845,911); o(lambda d:d[q['xp']]-d[q['rp']],n,50.24,2034,906)
o(lambda d:d[q['xp']]+d[q['hw']],r,50.24,1880,None); o(lambda d:d[q['xp']]-d[q['hw']],r,50.24,1986.5,None); o(lambda d:d[q['xp']]+d[q['hw']],r,55.24,1855,None); o(lambda d:d[q['xp']]-d[q['hw']],r,55.24,1963,None)
o(lambda d:d[q['hm']],r,50.24,2151,None); o(lambda d:-d[q['hm']],r,50.24,2298,None); o(lambda d:-d[q['xp']]+d[q['hw']],r,55.24,2430,None); o(lambda d:-d[q['xp']]-d[q['hw']],r,55.24,2520,None)
o(lambda d:d[q['PV']],BP,55.24,1730,None); o(lambda d:d[q['PV']],BP,53.67,1739,None); o(lambda d:-d[q['X2']],B+.02,58.57,2740,145)
o(lambda d:d[q['xw']]+d[q['sw']],A-.04,55.24,2879,500); o(lambda d:d[q['xw']]-d[q['sw']],A-.04,55.24,2993.5,501.5); o(lambda d:d[q['xw']]+d[q['lw']],A-.08,58.31,2851.5,247.5); o(lambda d:d[q['xw']]-d[q['lw']],A-.08,58.31,2980,251.5)
o(lambda d:d[q['W']],A,54.66,3099,None)
o(lambda d:d[q['xe1']]+d[q['se']],A-.04,55.24,1052,457); o(lambda d:d[q['xe1']]-d[q['se']],A-.04,55.24,1212,463); o(lambda d:d[q['xe1']]-d[q['le']],A-.08,53.68,1229,612); o(lambda d:d[q['xe2']]+d[q['le']],A-.08,58.31,592,130); o(lambda d:d[q['xe2']]-d[q['le']],A-.08,58.31,789,138)
o(lambda d:d[q['xp']]+d[q['tw']],BP-.10+.028,54.66,1864,476); o(lambda d:d[q['xp']]-d[q['tw']],BP-.10+.028,54.66,1976,479)
def res(p,full=False):
    c=[*p[:3],p[3],p[4],p[6],p[5]]; d=p[8:]; P=np.array([[f(d)+XC,y+YC+(d[17] if abs(y-A)<.2 else 0),z] for f,y,z,_,_ in O]); uv,_=v.project(P,c); f=v.focal(c[5]); nn=(uv-[v.W/2,v.H/2])/f; r2=(nn**2).sum(1,keepdims=True); uv=nn*(1+p[7]*r2)*f+[v.W/2,v.H/2]
    e=np.array([[uv[i,0]-O[i][3],0 if O[i][4] is None else uv[i,1]-O[i][4]] for i in range(len(O))]); 
    if full: return e
    return np.concatenate([e.ravel()/2.5,(d-pr)/sg,[(c[5]-36.6)/.7,p[7]/.02]])
b=None
r=least_squares(res,[-76,37,47.5,-105,4,2,36.6,0]+pr,loss='soft_l1',x_scale=[1,1,1,1,1,1,1,.01]+[.1]*len(pr)); p=r.x; e=res(p,True)
c=[*map(float,p[:5]),float(p[6]),float(p[5])]; print(np.round(c,3),'k',round(p[7],4),'rms',np.sqrt((e**2).mean()))
for k,a,b_ in zip(names,p[8:],pr): print(k,round(a,3),b_)
print(np.round(e,1).tolist()); json.dump({'14':c,'k14':float(p[7])},open('p14b.json','w'))
