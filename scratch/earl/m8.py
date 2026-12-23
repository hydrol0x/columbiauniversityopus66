from ph3 import *
p=np.load('ph3.npy'); c=Cam(p)
for u in (2311,2338): print('S plane',u,c.on(1,-7.89,u,2500))
for u in (2296,2300,2311): print('pav E face',u,c.on(0,-81.9,u,2500))
print('pav cornice corner',[c.on(0,-81.9+.58,u,1875) for u in (2262,2270)])
q=np.load('../lewisohn/ph.npy'); w=Cam(q,2048.)
X=-99.07
def W(n,x,y,X=X): r=w.on(0,X,2380+x/4,1350+y/4); print('W %-24s y %6.2f z %6.2f'%(n,r[1],r[2]))
for n,x in (('corner N',378),('win1 L',462),('win1 R',528),('jamb?',545),('pil L',562),('pil R',618),('pil pier',628),('cwin L',640),('cwin R',740),('pil2 L',765),('pil2 R',822),('win3 L',845),('win3 R',915),('pier L',940),('pier step',1000),('corner S',1060)): W(n,x,1850)
print('basement')
for n,x in (('corner',372),('w1 L',472),('w1 R',528),('door L',645),('door R',742),('w2 L',858),('w2 R',915),('corner S',1070)): W(n,x,2150)
print('z')
for n,x,y in (('apex sima',722,1060),('cornice corner S',1108,1248),('cornice corner N',335,1220),('corona bottom',700,1270),('frieze bottom',700,1337),('arch bot',700,1392),('lintel up top',700,1392),('lintel up bot',700,1417),('panel bot(sill top)',700,1622),('sill bot',700,1640),('stone panel top',690,1660),('panel bot',690,1705),('lintel lo top',690,1728),('lintel lo bot',690,1752),('win bot',690,1965),('sill bot',690,1985),('ledge top',880,2005),('ledge bot',880,2035),('bwin top',888,2075),('bwin bot',888,2183),('door top',690,2070),('door bot',690,2255),('ground',690,2290)): W(n,x,y)
