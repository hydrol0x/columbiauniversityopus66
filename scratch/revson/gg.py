from gp import *
Kp['1100']=[160.87,-21.5,50.02,2.11,7.24,54.2,-.08]; Kp['1104']=[162.09,-17.62,50.26,13.4,10.07,54.2,-.28]; Kp['1116']=[167.05,-15.29,50.11,-34.05,7.1,54.2,-.86]
k=dict(sc=2.0,ox=0,oy=0)
if __name__=='__main__':
  for s,L in {1100:[('lawnSW base',495,518),('lawn S wall far',590,482),('steps left',190,500),('tub base',270,570),('tub L',230,560),('tub R',312,560),('table c',120,620),('railcorner base',222,512),('table2 c',578,515),('dark bench far L',668,467),('dark bench far R',722,467),('cobble edge near',1180,716),('cobble edge far',760,500),('lamp base',78,475)],
     1104:[('lawnSW base',810,580),('steps left base',480,555),('tub base',636,668),('table c',545,715),('table2 c',872,572),('rail post corner',560,650),('lamp base',318,535),('cobble',960,600),('far bench L',860,505),('far bench R',965,508)],
     1116:[('lawnSW base',357,565),('table2 c',415,545),('tub base front',250,720),('steps base left',0,560),('lawn NW',0,0)]}.items():
    print(s)
    for n,u,v in L: print('  ',n,G(s,u,v,**k))
  # heights
  print('lawn wall top 1100',up(1100,G(1100,495,518,**k),495,458,**k),'1104',up(1104,G(1104,810,580,**k),808,505,**k),'1116',up(1116,G(1116,357,565,**k),357,465,**k))
