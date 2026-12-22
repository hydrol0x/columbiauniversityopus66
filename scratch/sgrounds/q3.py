import sys; sys.path.insert(0,'.')
from g4 import *
def T(s,ox,oy,pts,z=40.8):
    print(s,'cam',[round(q,2) for q in cam(s)[:5]])
    for n,(x,y,*zz) in pts.items(): print('   ',n,ground(s,(x-ox)*4,(y-oy)*4+400,zz[0] if zz else z)[:2])
T(1316,0,0,dict(kerbcorner=(535,366),kerbN2=(700,318),bedS=(520,360),bandL=(170,250),bandNear=(760,430),bandOuter=(640,438),gapW=(280,272),gapE=(240,270),sign=(525,335),hexcorner=(560,380),benchL=(745,316),pole=(462,240),lamp=(782,265)),40.87)
T(1320,960,0,dict(b1=(1262,305),b2=(1293,303),b3=(1325,301),hedgeS=(1215,310),gapS=(1600,350),gapN=(1660,390),sillout=(1620,395),bandL=(1160,240),rampend=(1095,342),rampW=(1000,438)))
T(1326,0,440,dict(b1=(35,858),b2=(133,848),b3=(220,836),corner=(285,800),bandR=(320,870)))
T(1332,960,440,dict(bandNW=(1165,843),bandE=(1420,833),bandEs=(1425,838),bandS=(1540,850),kerbL=(1175,745),kerbR=(1420,833),cover=(1318,815),cover2=(1450,850),hedge2=(1715,840),bin1=(1790,880),railp=(1190,878)))
T(1338,0,880,dict(cheekS=(960,1318),cheekFar=(320,1140),stairL=(130,1160),stairR=(320,1155),band=(620,1225),bandL=(300,1295),kerbWfar=(118,1160),kerbWnear=(90,1310),kerbWo=(30,1310),rampkerb=(520,1130)))
T(1344,960,880,dict(cabL=(1705,1262),cabR=(1835,1268),pole=(1895,1222),gateL=(1742,1305)))
T(1350,0,1320,dict(cover=(695,1671),kerbLnear=(215,1750),kerbLo=(175,1755),kerbLfar=(380,1580),screenE=(372,1590),kerbRnear=(900,1750),kerbRfar=(550,1560),bike=(420,1600),padE=(440,1565),pole=(870,1590)))
T(1356,960,1320,dict(kerbR=(1880,1750),kerbRf=(1360,1575),padNE=(1140,1600),pad1=(1090,1640),pad2=(1060,1655),pillar=(1115,1640),pillar2=(1140,1620),step=(1250,1560),bench=(1090,1625),lamp=(1410,1555)))
