from up import *
G=46.95
bw=5*.2065; bc=lambda c: round((c-bw/2)/.2065)*.2065+bw/2
P=[(-36.45,bc(149.7)-bw/2,G,327,1037),(-36.45,bc(149.7)+bw/2,G,542,1029),(-36.45,bc(156.8)-bw/2,G,1660,972),(-36.45,bc(156.8)+bw/2,G,1800,962),
 (-42.28,151.1,46.99,767,856),(-42.28,146.05,46.99,188,878),(-50.2,146.05,47.0,411,822),(-68,151.1,47.02,778,752),(-68,146.05,47.02,644,746)]
A=np.array(P,float)
RO=[(670,1125),(850,1050),(1000,1020),(1150,1005),(1600,1032),(1850,1082),(1980,1122)]; RI=[(1000,1092),(1485,1072),(1665,1122)]
def res(c):
    r=[(pj(c,A[:,:3])-A[:,3:]).ravel()/3]
    for R,L in ((2.47,RO),(1.5,RI)):
        r.append([ (np.hypot(*(oz(c,p,G)[:2]-(-33.35,153.35)))-R)*60 for p in L])
    e=pj(c,[(-33.35,153.4,G+.29)])[0]; r.append([(e[0]-1330)/4]); return np.concatenate(r)
best=None
for y0 in (150,153,156,159):
  for x0 in (-30,-27,-24):
    for f in (1300,1600):
        s=least_squares(lambda x:res(x),[x0,y0,48.6,165,0,0,f],loss='soft_l1',x_scale=[1,1,.3,5,3,2,200])
        if best is None or s.cost<best.cost: best=s
c=best.x; print(np.round(c,3),best.cost); print(np.round(pj(c,A[:,:3])-A[:,3:],1).tolist()); 
for R,L in ((2.47,RO),(1.5,RI)): print([round(float(np.hypot(*(oz(c,p,G)[:2]-(-33.35,153.35)))),2) for p in L])
json.dump(list(c),open('up.json','w'))
for n,p in (('drum L',(1176,1105)),('strip far edge',(300,1003)),('strip far edge2',(1950,920)),('white far',(300,1034)),('band N far',(1980,960))): print(n,oz(c,p,G).round(2))
