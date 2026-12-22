from pnp import *
def g(k,z,*p): c=load(k); return [tuple(round(float(q),2) for q in on(a,c,2,z)[:2]) for a in p]
print('1822 bed kerb',g(1822,40.0,(640,720),(600,650),(520,550),(460,480),(433,442)),'trees',g(1822,40.0,(190,500),(410,440)))
print('1822 pale/brick',g(1822,39.95,(1060,565),(900,520),(800,500),(660,470)), 'bins',g(1822,39.95,(1090,480),(735,482),(655,460),(945,528)))
c=load(1812); print('1812 tree/lamp',g(1812,40.0,(250,480),(665,470),(640,440)))
print('1820 letters',[np.round(on(a,load(1820),0,-54.42),2)[1:].tolist() for a in ((640,342),(792,348),(640,335),(640,350))])
print('2028 letters',[np.round(on(a,load(2028),1,-195.95),2)[[0,2]].tolist() for a in ((792,420),(892,385))])
