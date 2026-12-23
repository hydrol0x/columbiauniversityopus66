from cal import *
f=lambda a,b:(2700+a/2.1429,1300+b/2.1429)
V='drone1:248'
def at(n,a,b,z): print(n,on(V,*f(a,b),'z',z))
for z in (55.38,): 
    at('L nw',523,1550,z);at('L sw',645,1578,z);at('L se',720,1413,z);at('L ne',607,1387,z)
    at('M nw',812,1125,z);at('M ne',835,1077,z);at('M se',1130,1130,z);at('M sw',1110,1178,z)
at('L sw foot',645,1680,53.69); at('L nw foot',523,1648,53.69); at('M sw foot',1110,1270,53.69); at('M nw foot',808,1208,53.69)
for z in (55.5,56.7):
    at('B sw',1040,1022,z);at('B se',1187,680,z);at('B ne',935,642,z);at('B nw',775,975,z)
at('B sw foot',1050,1070,53.69); at('B nw foot',757,1012,53.69)
# gallery
at('gal cheek top SW',795,695,68.67); at('gal top N',605,660,68.67); at('gal top SE',970,378,68.67)
print('gal at y=-84', on(V,*f(795,695),'y',-84), on(V,*f(970,378),'y',-84), 'lower tray front W', on(V,*f(778,985),'y',-84), 'tray top front', on(V,*f(785,915),'y',-84), on(V,*f(950,580),'y',-84))
print('cheek plane x=169', *[on(V,*f(a,b),'x',169.04) for a,b in ((795,695),(605,660),(585,950),(755,980),(797,740),(750,915))])
# parapet of the wing
print('screen W end..', on(V,*f(1010,1842),'y',-89.6)); 
