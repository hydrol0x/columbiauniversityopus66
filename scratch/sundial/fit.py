import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F,numpy as np
from scipy.optimize import least_squares
v=F.v
def cv(p,k,o): return np.array([[o[0]+x/k,o[1]+y/k] for x,y in p])
a=lambda p: cv(p,1.6,(1030,1540)); b=lambda p: cv(p,1.05,(1030,1640))
OBS={'148':dict(top=a([(430,168),(590,198),(752,211),(912,215),(1072,208),(1232,194),(1392,172),(1552,140),(430,112),(752,46),(950,38),(1120,39),(1232,48),(1392,64),(1552,90)]),
 foot=a([(430,360),(590,405),(752,425),(960,430),(1120,424),(1232,412),(1392,385),(1552,345)]),
 ring=a([(112,418),(272,485),(380,513),(592,537),(752,542),(912,543),(1072,535),(1282,520),(1392,504),(1552,478),(1712,440),(1872,383),(112,292),(200,250),(272,232),(1632,205),(1712,225),(1800,250),(1872,290)]),
 gnd=a([(60,520),(112,565),(1712,583),(1872,508)]), disc=a([(758,100),(1262,98),(1005,66),(1000,132)]),
 ros=[(k,p) for k,p in zip((-3,-1,1,3),a([(457,260),(712,303),(1080,304),(1410,270)]))], fig=[(k,p) for k,p in zip((-2,0,2,4),a([(562,288),(890,305),(1262,292),(1518,250)]))]),
 '150':dict(top=b([(430,232),(494,263),(598,298),(703,316),(808,325),(913,328),(1018,330),(1123,326),(1228,317),(1333,300),(1438,275),(1543,242),(430,118),(808,38),(1018,34),(1228,50),(1333,62),(1438,85),(1543,125)]),
 foot=b([(430,440),(494,482),(598,522),(670,540),(1543,460),(1438,505),(1350,530),(1300,543)]),
 ring=b([(40,500),(73,360),(180,270),(285,215),(1613,210),(1753,270),(1858,340),(1940,420),(1955,510)]), gnd=np.zeros((0,2)), disc=b([(743,130),(1242,135),(985,78),(990,191)]), inner=b([(870,126),(1113,126),(990,97),(995,153)]),
 ros=[(k,p) for k,p in zip((-3,-1,1,3),b([(471,342),(772,421),(1185,427),(1503,361)]))], fig=[(k,p) for k,p in zip((-2,0,2,4),b([(598,390),(972,432),(1372,398),(1582,320)]))])}
P=F.poses('tour'); F.lens('tour'); F.size(3840,2160); fr=['148','150']; C0={f:np.array(P[f],float) for f in fr}
T=np.linspace(0,2*np.pi,721)
def seg(p,q):   # distance of points p to the polyline q
    A,B=q[:-1],q[1:]; d=B-A; L=(d**2).sum(1)+1e-9; t=np.clip(((p[:,None]-A)*d).sum(2)/L,0,1); e=np.linalg.norm(p[:,None]-A-t[...,None]*d,axis=2); return e.min(1)
W0=42.06
def geo(x): return dict(cx=x[0],cy=x[1],R1=x[2],R2=x[3],h1=x[4],h2=x[5],Rd=x[6],th=x[7],Ri=x[8],zr=x[9])
def cams(x): return {f:C0[f]+np.array([x[10+6*i],x[11+6*i],x[12+6*i],x[13+6*i],x[14+6*i],0,x[15+6*i]]) for i,f in enumerate(fr)}
def circ(g,R,z): return np.stack([g['cx']+R*np.cos(T),g['cy']+R*np.sin(T),0*T+W0+z],1)
def res(x,full=False):
    g=geo(x); r=[]; c=cams(x)
    for i,f in enumerate(fr):
        o=OBS[f]; pr=lambda X: v.project(X,c[f])[0]
        for n,R,z in (('top',g['R1'],g['h2']),('foot',g['R1'],g['h1']),('ring',g['R2'],g['h1']),('gnd',g['R2'],0),('disc',g['Rd'],g['h2']),('inner',g['Ri'],g['h2'])):
            if n in o and len(o[n]): r.append(seg(o[n],pr(circ(g,R,z)))/4)
        for n in ('ros','fig'):
            for k,p in o[n]: t=g['th']+np.radians(15*k); q=pr(np.array([[g['cx']+g['R1']*np.cos(t),g['cy']+g['R1']*np.sin(t),W0+g['zr']]]))[0]; r.append((q-p)/4)
        q=x[10+6*i:16+6*i]; r.append(q/np.array([.5,.5,.12,.4,.4,.5]))
    r.append(np.array([(g['h1']-.32)/.02,(g['h2']-.67)/.02])); 
    return np.concatenate(r)
x0=np.concatenate([[-.4,-120.7,1.13,1.73,.32,.67,.46,np.pi/2,.22,.5],np.zeros(12)])
s=least_squares(res,x0,x_scale=np.array([.1,.1,.05,.05,.02,.02,.02,.02,.02,.02]+[.2,.2,.05,.2,.2,.2]*2),loss='soft_l1'); g=geo(s.x); print({k:round(float(q),4) for k,q in g.items()}); print('th deg',np.degrees(g['th'])); print('pose corr',s.x[10:].round(3)); r=res(s.x); print('cost',s.cost,'rms px',4*np.sqrt((r**2).mean()))
np.save('/tmp/claude-0/s/948675706019/scratchpad/sundial/fit.npy',s.x)
