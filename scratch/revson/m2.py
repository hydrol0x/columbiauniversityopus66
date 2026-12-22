from gp import *
s=1024
P=lambda n,u,v,z=ZD: print(n,G(s,u,v,z))
for n,u,v in [('post1',1393,765),('post2',1143,730),('post3',963,686),('post4 corner',728,655),('hydrant',847,683),('landing R at stair?',1060,690),('band in L',500,632),('band in R',1500,835),('band in mid',1050,738),('band edge up',640,628),('EW band near',690,864),('EW band far',1050,745),('left rail post',690,612),('left rail post2',606,628),('Sbins',390,638),('bin3',495,628),('S rail post',187,640),('S rail post2',318,635),('S curb',10,662),('S curb2',350,634)]: P(n,u,v)
print('rail h',up(s,G(s,1143,730),1143,583),up(s,G(s,1393,765),1393,595),up(s,G(s,963,686),963,568),up(s,G(s,728,655),728,556))
# gap facade philosophy, stair handrail
print('Kent N face pts y=-72', [VY(s,u,v,-71.9).tolist() for u,v in [(690,400),(890,400),(990,400),(1080,430)]])
print('Phil corner on y=-62.8',VY(s,1180,400,-62.8),VY(s,1165,250,-62.8))
for n,u,v in [('stair hr top',965,560),('stair hr bot',1055,690)]: print(n, VY(s,u,v,-68.6), VY(s,u,v,-65.5))
