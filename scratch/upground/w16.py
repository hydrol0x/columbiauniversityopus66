from w8 import *
R=lambda f,t,p:(lambda c,d:(np.array(c[:3],float),d/np.linalg.norm(d)))(*dray(f,t,*p))
def onz(r,z): o,d=r; t=(z-o[2])/d[2]; return (o+d*t).round(2)[:2]
k=lambda cu,cv,x,y,w=1500:(cu+(x-480)*w/960,cv+(y-270)*w/960)
print('cam396',R('tour','396',(0,0))[0].round(2))
for n,x,y in [('near leg L',577,376),('near leg R',700,372),('far leg',783,325),('slab far corner',875,283),('kerb near',0,520),('second kerb corner',958,222),('grate',915,293)]: print(n,onz(R('tour','396',k(960,1500,x,y)),46.3))
print('cam422',R('tour','422',(0,0))[0].round(2))
for n,x,y in [('leg L',382,362),('leg R',440,368),('kerb L',285,340),('kerb corner R',690,357),('next bed corner',668,390),('hoop start',320,410),('hoop far',600,460)]: print(n,onz(R('tour','422',k(2300,1850,x,y)),46.3))
