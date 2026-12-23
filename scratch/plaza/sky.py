import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/plaza'); import tr, numpy as np
ze,s=67.88,3.5/9.265; yn=-72.33+1.0; xw=55.1-1.0
# N slope: z = ze + s*(yn-y);  W slope: z = ze + s*(x-xw)
def hit(q,U,V,k):
    o,d=tr.ray(q,U,V)
    if k=='N': t=(ze+s*(yn-o[1])-o[2])/(d[2]+s*d[1])
    else: t=(ze+s*(o[0]-xw)-o[2])/(d[2]-s*d[0])
    return np.round(o+d*t,2)
P=lambda u,v:(60+.8*u,960+.8*v)
for k,L in (('N',[(130,208),(170,208),(278,187),(260,238),(300,240),(372,250),(425,258),(465,268),(230,185),(455,222),(312,128),(618,168)]),('W',[(692,256),(618,168)])):
    for u,v in L: print(k,(u,v),hit('drone2:206',*P(u,v),k))
print('hatches'); Q=lambda u,v:(100+u/3.2,1040+v/3.2)
for u,v in [(235,275),(325,290),(400,290),(525,333),(605,345),(680,365),(825,385),(945,405),(1060,435),(575,235)]: print('N',hit('drone2:206',*Q(u,v),'N'))
print('W',hit('drone2:206',*Q(1645,400),'W'))
for n,u,v in (('stack NE foot',400,222),('stack NE foot r',530,165),('stack NW foot',985,322),('stack NW foot r',1115,262)): print(n,hit('drone2:206',*Q(u,v),'N'))
# tops of the stacks above the feet: height at the plan position of the foot
for n,(u,v),(u2,v2) in (('NE',(400,222),(392,70)),('NW',(985,322),(955,118))):
    p=hit('drone2:206',*Q(u,v),'N'); o,d=tr.ray('drone2:206',*Q(u2,v2)); t=np.dot((p-o)[:2],d[:2])/np.dot(d[:2],d[:2]); print(n,'top z',np.round(o+d*t,2),'foot',p)
