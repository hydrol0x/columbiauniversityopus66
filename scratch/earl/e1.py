from ph3 import *
p=np.load('ph3.npy'); c=Cam(p)
def E(n,u,v,x=-68.55): q=c.on(0,x,u,v); print('%-26s rel y %.2f z %.2f'%(n,q[1]-.30,q[2]))
for n,u,v in (('w1 up right outer jamb',3136,1900),('w1 lintel R',3177,2160),('pil1 L',3176,2100),('pil1 R hidden',3208,2100),('w1 sill top',3150,2151),('sill bot',3150,2172),('w1 head',3100,1893),('panel1 top',3100,2212),('panel1 bot',3100,2253),('panel1 R',3147,2220),
 ('w1 low lintel top',3100,2294),('low lintel bot',3100,2317),('w1 low R outer',3137,2320),('w1 low lintel R',3177,2300),('low sill top',3100,2596),('low sill bot',3100,2611),
 ('c up R outer jamb',3396,1905),('c sill R',3441,2160),('c sill top',3400,2164),('c sill bot',3400,2185),('insc top',3400,2187),('insc bot',3400,2253),('insc R',3440,2200),('hood top',3400,2256),('hood bot/ped top',3400,2262),('orn apex',3346,2256),('cornice bot',3400,2298),('door frame top',3400,2325),('frame outer R',3441,2350),('opening R',3413,2350),('transom bar',3400,2424),('vest. top',3400,2447),('vest R',3457,2500),
 ('pil2 L',3442,2400),('pil2 R',3480,2400),('w3 R outer',3623,2350),('w3 lintel R',3654,2330),('pil3 L',3655,2400),('pil3 R',3699,2400)): E(n,u,v)
for n,u,v in (('arch soffit',3150,1850),): E(n,u,v)
for n,u,v in (('win c L',3302,2350),('win c R',3398,2350)): E(n,u,v,-68.2)
