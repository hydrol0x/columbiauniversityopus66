from pose import *
z=42.68
solve(1040,[(128.0,-86.35,z,868,550),(133.95,-86.35,z,625,515),(142.3,-90.1,z,480,450),(142.3,-95.9,z,545,410),(124.3,-90.1,z,1020,527),(124.3,-95.9,z,985,458),(131.2,-86.95,z,740,528)],[132.5,-69.5,50,-85,-8],sc=1.9,wz=5)
from gp import *
Kp.update(json.load(open(PF))); k=dict(sc=1.9,ox=0,oy=0)
for n,u,v in [('line127.85 near',880,683),('line far',880,380),('S xwalk L near',705,358),('S xwalk R near',880,372),('dash E',340,615),('dash E2',415,570),('sharrow',510,505),('sharrow2',665,390),('bike',920,595),('dashed W',965,690),('dashed W2',945,585),('dashW3',940,470),('shelter base L',8,625),('shelter base R',185,530),('hedge box base R',300,455),('hedge base L',228,462),('bin',412,460),('curbE near',0,670),('curbE far',470,440),('pole',467,440),('ONLY left top',515,625),('ONLY right top',645,652),('arrow tip',622,548),('pole W',1022,460)]: print(n,G(1040,u,v,42.7,**k))
