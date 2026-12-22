from m import *
o=1.44; M=lambda n,u,v,off: print('%-22s'%n,(lambda r:(round(r[0]+31.515,2),r[1]))(m('A','C',u,v,off)))
a=m('A','C',1786,2600,o)[1]-m('A','C',1786,2700,o)[1]; print('m per px at column',a/100,'diam bottom',(1811-1764)*a/100,'top',(1804-1766)*a/100)
M('col base plinth bot',1786,2796,o+.45);M('col base top',1786,2776,o+.4);M('col neck ring',1786,2497,o+.35);M('cap top/arch bot',1786,2478,o+.45);M('archi top',1786,2459,o+.42);M('frieze top',1786,2424,o+.42);M('dentil bottom',1700,2430,o+.5);M('corona top',1771,2394,o+1.05);M('corona corner',1771,2396,o+1.05);M('cor bottom',1771,2404,o+1.0)
M('ent corner arris',1764,2440,o+.4);M('ent left',1623,2460,o+.4);M('ped top',1771,2318,o+.45);M('rail top',1720,2329,o+.35);M('rail bot',1720,2340,o+.35);M('bal bot',1720,2385,o+.35);M('blocking bot',1720,2397,o+.4)
M('ped L',1756,2360,o+.45);M('ped arris',1773,2360,o+.45);M('left ped l',1612,2370,o+.45);M('left ped arris',1640,2370,o+.45)
M('step1 top left corner',1514,2814,o+2);M('stylobate top',1786,2797,o+.5);
M('win2 TL glass',1758,2209,.3-.35);M('win2 TR',1796,2208,.3);M('win2 frame cornice top l',1683,2168,.65);M('cornice top r',1849,2140,.65);M('cartouche top',1745,2086,.6);M('sill3',1820,2084,.5);M('scroll bot',1712,2154,.5)
M('door top',1728,2508,.3);M('door frame top',1728,2492,.3);M('door L',1727,2600,.3);M('door frame l',1712,2600,.3);M('door R',1764,2600,.3)
M('antaL l',1665,2650,.7);M('antaL r',1710,2650,.7);M('antaR l',1812,2650,.7);M('antaR r',1870,2650,.3)
M('1F narrow sill top',1632,2747,.3);M('1F narrow top',1632,2528,.3);M('panel t',1610,2462,.3);M('panel b',1610,2500,.3)
for off in (1.5,2.5,3,3.5,4,4.5): print(off,'lamps',m('A','C',1599,2650,off),m('A','C',1736,2650,off),'mean',(m('A','C',1599,2650,off)[0]+m('A','C',1736,2650,off)[0])/2+31.515)
