import sys; sys.path.insert(0,'.')
from meas import *
from scipy.optimize import least_squares
Y0=-210.
S0=dict(xc=-.35,w=1.55,zt=46.0,zb=43.2,zg=40.95,zcb=48.6,yc=-210.7,zct=59.6,ybw=-211.9,zwb=51.0,wbw=2.5,zst=50.1,sw=.85,ysl=-211.9,zwt=59.0,zll=47.85, pd=.0)
P=3.64
SK=list(S0)
T3=lambda *q:[(a/3,b/3) for a,b in q]
obs=[] # frame,u,v,func
def add(f,uv,fn,w=1): obs.append((f,uv[0]/3,uv[1]/3,fn,w))
# signed k: +k = east (+x)
def win(f,k,TL=None,TR=None,BL=None,BR=None):  # seen from outside: left = east = +x
    for uv,s,z in ((TL,1,'zt'),(TR,-1,'zt'),(BL,1,'zb'),(BR,-1,'zb')):
        if uv: add(f,uv,lambda q,s=s,z=z,k=k:(q['xc']+k*P+s*q['w']/2,Y0,q[z]))
win(1760,-2,(1462,480),(1533,494),(1487,728),(1549,730)); win(1760,-3,(1618,521),(1668,533),(1645,731),(1685,733)); win(1760,-4,(1732,549),(1767,559),(1757,734),(1783,736)); win(1760,-5,(1818,574),(1844,581),(1838,736),(1862,738))
win(1764,-2,(1505,403),(1603,428),(1538,712),(1622,715)); win(1764,-3,(1712,458),(1778,478),(1748,714),(1801,717)); win(1764,-4,(1860,497),(1905,509),(1890,716))
win(1744,3,(1036,795),(1238,729)); win(1744,4,(720,893),(839,856)); win(1744,5,(512,959),(593,934)); win(1744,6,(377,1000),(431,984)); win(1744,2,(1580,617)); win(1744,7,(225,1068),(247,1062))
win(1748,4,(27,940),(265,952)); win(1748,3,(585,962),(840,970)); win(1748,2,(1172,975),(1418,980))
for u,v,k in ((555,628,4.5-0),(985,638,2.5),(1440,652,1.5),(125,620,4.5)):
    if u==555: k=3.5
    add(1748,(u,v),lambda q,k=k:(q['xc']+k*P,q['yc']+.7,q['zcb']))
for u,v,k in ((300,132,4.5),(522,138,3.5),(748,142,2.5+1-1),(980,150,1.5+1-0)): pass
for u,v,k in ((522,138,4.5-1),(748,143,3.5-1+0),): pass
caps=[(300,133),(522,138),(748,143),(980,150),(1213,158),(1445,172),(1665,185)]
# at the base the column at u=985 is k=2.5; its capital is the one straight above: u 980
for (u,v),k in zip(caps,(5.5,4.5,3.5,2.5,1.5,.5,-.5)): add(1748,(u,v),lambda q,k=k:(q['xc']+k*P,q['yc']+.6,q['zct']))
add(1748,(707,553),lambda q:(q['xc']+3*P+q['wbw']/2,q['ybw'],q['zwb'])); add(1748,(1253,570),lambda q:(q['xc']+2*P-q['wbw']/2,q['ybw'],q['zwb']))
add(1748,(785,225),lambda q:(q['xc']+3*P+q['wbw']/2,q['ybw'],q['zwt'])); add(1748,(1160,236),lambda q:(q['xc']+2*P-q['wbw']/2,q['ybw'],q['zwt']))
for k,a,b in ((3,(760,637),(845,647)),(2,(1123,645),(1209,655)),(4,(395,625),(482,635))):
    add(1748,a,lambda q,k=k:(q['xc']+k*P+q['sw']/2,q['ysl'],q['zst'])); add(1748,b,lambda q,k=k:(q['xc']+k*P-q['sw']/2,q['ysl'],q['zst']))
for u,v in ((0,722),(960,735),(1600,752)): add(1748,(u,v),lambda q,u=u:(None,Y0,q['zll']))  # underside of ledge meets the wall
# ground line at the wall
for f,u,v in ((1764,1130,993),(1764,1870,882),(1760,690,1015),(1760,1880,845)): add(f,(u,v),lambda q:(None,Y0,q['zg']))
F=sorted({o[0] for o in obs}); guess={1760:[6,-201,42.5,-125,14,55.5,0],1764:[4,-203,42.5,-115,12,55.5,0],1744:[8,-203,42.5,-60,30,55.5,-15],1748:[8.6,-203,42.5,-90,38,55.5,0]}
def unpack(p): return dict(zip(SK,p[:len(SK)])),{f:np.array(list(p[len(SK)+6*i:len(SK)+6*i+5])+[55.5,p[len(SK)+6*i+5]]) for i,f in enumerate(F)}
SIG=dict(xc=.1,w=.15,zt=.08,zb=.08,zg=.3,zcb=.2,yc=.4,zct=.2,ybw=.8,zwb=.2,wbw=.5,zst=.15,sw=.2,ysl=.8,zwt=1,zll=.15,pd=.01)
def res(p,full=False):
    q,C=unpack(p); r=[]
    for f,u,v,fn,w in obs:
        X=fn(q); c=C[f]
        if X[0] is None:
            x,z=ony(c,u,v,X[1]); d=np.linalg.norm([x-c[0],X[1]-c[1],z-c[2]]); r+= [(z-X[2])/d*342*w,0]; continue
        uv,_=vm.project(np.array([X]),c); r+=[(uv[0][0]-u)*w,(uv[0][1]-v)*w]
    n=len(r)
    r+= [(q[k]-S0[k])/SIG[k]*1.5 for k in SK]
    r+= [(C[f][2]-q['zg']-1.62)/.06*1. for f in F]
    if full: return np.array(r[:n]).reshape(-1,2),q,C
    return r
if __name__=='__main__':
    p0=list(S0.values())
    for f in F: g=guess[f]; p0+=g[:5]+[g[6]]
    best=None
    s=least_squares(res,p0,loss='soft_l1',f_scale=2.,max_nfev=4000,x_scale=[.1]*len(SK)+[1,1,1,5,5,5]*len(F)); r,q,C=res(s.x,True)
    print({k:round(float(v),3) for k,v in q.items()})
    for f in F: e=np.array([np.hypot(*r[i]) for i,o in enumerate(obs) if o[0]==f]); print(f,np.round(C[f],2),'median err',np.median(e).round(2),'max',e.max().round(2),np.round(e,1))
    PF='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad09eb5e50d2a1910/poses_mine.json'; d=json.load(open(PF))
    for f in F: d[str(f)]=[round(float(v),3) for v in C[f]]
    json.dump(d,open(PF,'w'),indent=0)
