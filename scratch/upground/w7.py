from l3 import *
s=1920/1817
c0=cam('tour',446); print(np.round(c0,2)); c=np.array([-48.13,65.78,47.84,-83.24,7.3,0.]); 
C=lambda o,x0,y0: (lambda x,y:o((x-x0)*s,(y-y0)*s))
q=C(c1(1400,1400,1200),0,1533)
for nm,cc in (('new',np.array([*c0[:5],c0[6]])),('mine',c)):
    for n,p,z in [('board foot L',(266,1873),46.2),('foot R',(306,1873),46.2),('kerb end near hedge',(368,1885),46.25),('kerb L',(0,1930),46.25),('hoop L',(60,1850),46.25),('hoop R',(385,1875),46.25),('film corner',(500,1862),46.2)]: print(nm,n,onz(cc,q(*p),z))
c0=cam('tour',420); print(np.round(c0,2)); cc=np.array([*c0[:5],c0[6]]); q=C(c1(3400,1500,900),908,0)
for n,p,z in [('hedge end E',(1370,325),46.2),('hoop start',(1380,340),46.25),('hoop end',(1815,470),46.25),('lamp foot',(1192,342),46.2),('block L',(1243,175),46.2),('block R',(1370,183),46.2),('kerb far',(1640,212),46.2)]: print(n,onz(cc,q(*p),z))
c0=cam('tour',422); print(np.round(c0,2)); cc=np.array([*c0[:5],c0[6]]); q=C(c1(3200,1500,1300),0,0)
for z in (47.3,47.5,47.7): print('board top L,R',z,onz(cc,q(395,385),z),onz(cc,q(520,370),z))
