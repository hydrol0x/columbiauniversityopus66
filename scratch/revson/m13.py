from pose import *
o=lambda u,v:(u-1216,v-684)
solve(1112,[(180.6,22.8,52.75,*o(2030,948)),(198.5,22.8,52.75,*o(2292,948)),(167.4,23,48.45,*o(1815,1013))],[162,-13,50,75,-2],sc=1.9,wz=5,lines=[(177.1,21.3,[o(1940,700),o(1945,995)]),(180.6,21.3,[o(2026,700),o(2022,1000)]),(198.5,21.4,[o(2290,700),o(2292,995)]),(201.8,21.4,[o(2350,700),o(2345,1000)]),(160.6,27.35,[o(1677,740),o(1682,980)])])
from gp import *
Kp.update(json.load(open(PF))); k=dict(sc=1.9,ox=0,oy=0)
for zz in (45.0,45.96,46.0): 
  print(zz)
  for n,u,v in [('step1 L front',1550,1350),('step1 R front',1800,1345),('wall base near',2100,1330),('wall base far',1835,1130),('ivy tip',1690,1275),('upper wall front L',1645,1300),('upper wall front R',1765,1300),('ivy back L',1660,1140),('ivy back R',1830,1140),('right step end',1950,1310),('far bed',1740,1070)]: print('  ',n,G(1112,*o(u,v),zz,**k))
