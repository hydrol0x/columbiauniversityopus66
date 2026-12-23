import json; from ba import *
B=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/sipa4k/ba.json'))['c']; C={k:np.array(B['drone1:'+k],float) for k in ('270','278','282')}
O=dict([('282',dict(c1=(1575,1601.7),c2=(1655,1628.3),c3=(1680,1606.7),c4=(1616.7,1584),fS=(1598.3,1599.3),tS=(1629.3,1401.7),tN=(1640.7,1396.7),kS=(1662.7,1502.7))),
('278',dict(c4=(3357.7,1620),c1=(3411.7,1625.7),c2=(3430,1606.7),c3=(3376.7,1604),tN=(3386,1377.3),tS=(3405,1377.3),fN=(3380.7,1618.3),fS=(3400.7,1618.3))),
('270',dict(c3=(1729,2125),c2=(1782,2100),c1=(1906,2140),kN=(1721.5,1877.5),tN=(1763,1715),tS=(1778,1715),fN=(1847,2148),fS=(1870,2145)))])
def pts(p):
    x,y,a,L,W,zp,b,bx,by,t,uf,uk,zk,ut,zt=p; ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b)
    P=lambda u,v:(x+u*ca-v*sa,y+u*sa+v*ca,zp); Q=lambda u,v,z:(x+bx+u*cb-v*sb,y+by+u*sb+v*cb,z)
    return dict(c1=P(-L,-W),c2=P(L,-W),c3=P(L,W),c4=P(-L,W),fN=Q(uf,t,zp),fS=Q(uf,-t,zp),kN=Q(uk,t,zk),kS=Q(uk,-t,zk),tN=Q(ut,t,zt),tS=Q(ut,-t,zt))
def res(q,free=True):
    p=q[:15]; X=pts(p); r=[]
    for i,(k,o) in enumerate(O.items()):
        d=q[15+2*i:17+2*i]
        for n,uv in o.items(): r+=list((proj(C[k],X[n])+d-uv)/3)
    r+=list(q[15:]/10); r.append((p[7]*0+p[8]*0)); return r
q0=np.array([196.2,-14.45,-.1,.58,.32,49.76,-.1,0,0,.1,-.36,.46,51.3,.02,52.5]+[0]*6)
s=least_squares(res,q0,loss='soft_l1',x_scale=[1,1,.2,.2,.2,.3,.2,.2,.2,.1,.3,.3,1,.3,1]+[10]*6); q=s.x
print(dict(zip('x y a L W zp b bx by t uf uk zk ut zt'.split(),q[:15].round(3)))); print('image shifts',q[15:].round(1)); X=pts(q)
for i,(k,o) in enumerate(O.items()): print(k,{n:(proj(C[k],X[n])+q[15+2*i:17+2*i]-uv).round(1).tolist() for n,uv in o.items()})
