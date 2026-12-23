from ph3 import *
p=np.load('ph3.npy'); c=Cam(p); XB=-68.68; YB=-5.96
def E(n,u,v,x=XB): q=c.on(0,x,u,v); print('E %-26s y %.2f z %.2f'%(n,q[1],q[2]))
def S(n,u,v,y=YB): q=c.on(1,y,u,v); print('S %-26s x %.2f z %.2f'%(n,q[0],q[2]))
E('pier L',2832,2000);E('pier R/ step',2912,2000);E('pier R2',2912,2000,XB-.12);E('step2',2937,2000,XB-.3);E('p2',2938,2000,XB);
for n,u,v in (('cap band top',2832,1833),('cap band bot',2832,1878),('stone arch bot',2832,1833),('stone arch top',2832,1768),('brick frieze top',2832,1702),): E(n,u,v)
E('cornice corona bottom',2808,1672,-68.15);E('corona top',2808,1650,-68.12);E('sima top',2803,1627,-68.1)
for n,u,v in (('base ledge top',2820,2658),('ledge bottom',2820,2697),('brick bottom/plinth top',2832,2628),): E(n,u,v,-68.6)
E('base plinth top',2806,2868,-68.45);E('ground',2806,2930,-68.4)
print()
# south wall
for n,u,v in (('win R up',2776,1920),('win L up',2731,1950),('win R lo',2778,2340),('win L lo',2731,2350),('win2 R',2643,2370),('win2 L',2611,2380),('pil line 2705',2705,2400),('pil line 2700',2700,2400),
 ('lintel up top',2782,1885),('lintel up bot',2776,1921),('sill up top',2780,2163),('sill up bot',2780,2182),('panel top',2776,2218),('panel bot',2776,2255),('panel R',2776,2218),('panel L',2732,2230),('lintel lo top',2784,2297),('lintel lo bot',2778,2331),('sill lo top',2783,2603),('sill lo bot',2783,2620),
 ('sill R',2783,2603),('sill L',2730,2612),('lintel R',2784,2300),('lintel L',2727,2310),('b win1 R',2747,2730),('b win1 L',2718,2730),('b win1 bot',2747,2877),('b win2 R',2625,2735),('b win2 L',2595,2735),('slit L',2666,2766),('slit R',2673,2816),('body W corner',2545,2700),('ctr corner',2500,2700)): S(n,u,v)
print('central block y=-7.9')
for n,u,v in (('corner E',2494,2700),('win R',2490,2500),('win L',2424,2500),('sill bot',2490,2640),('win bot',2487,2622),('mid rail',2490,2505),('bwin R',2480,2740),('bwin L',2410,2740),('bwin bot',2480,2870),('W corner',2345,2700),('W corner base',2340,2750),('chamfer',2290,2700)): S(n,u,v,-7.9)
