from m import *
P0=ray(1880,320,180)[0]; print('cam1880',P0)
G=lambda s,u,v,z=40.77: ground((s,u,v),z)[:2]
for d in (0,.4):
    tri.P['1880'][2]=P0[2]+d
    print('eye +',d)
    print(' posts tops z .95', [G(1880,u,v,40.77+.95) for u,v in ((80,300),(213,302),(323,290),(412,280))])
    print(' hedge top edges at 1.0', [G(1880,u,v,40.77+1.0) for u,v in ((95,272),(200,260),(300,254),(400,262),(480,275),(560,290),(630,308))], ' near edge', [G(1880,u,v,40.77+1.0) for u,v in ((130,290),(240,290),(340,280),(440,290))])
    print(' hedge end foot', G(1880,118,345), G(1880,40,345), 'box', G(1880,95,300,41.3))
    print(' pole foot over hedge', top(1880,508,272,y=-143.6))
    print(' lamp far', [top(1880,139,193,y=yy) for yy in (-150,-155)])
