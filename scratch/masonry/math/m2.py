import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/masonry/earl')
import wall; from wall import *
wall.XC=wall.YC=0
P=load('drone1'); k=172 if 172 in P else '172'
B=lambda x,y:(3470+(x-909)/908*420, 1262.5+y/1022*315)
X=-100.20
def f(n,x,y,dx=0):
    r=hit(P,k,B(x,y),(X+dx,0,0),(1,0,0)); print('%-10s'%n,'y %.2f  m %+.2f  z %.2f  h %.2f'%(r[1],r[1]-40.58,r[2],r[2]-47.62))
for n,x,y in [('pA0',1030,440),('pA1',1108,487),('pB0',1175,545),('pB1',1255,587),('pC0',1437,715),('pC1',1525,762),('pD0',1600,825),('pD1',1668,868),('pAtop0',1068,75),('pBtop0',1210,165),('pCtop0',1475,325),('pDtop1',1720,465),('beltnose',1300,680),('slabL',955,20),('slabR',1000+40,40),('bandtop',1300,150),('bandbot',1300,205),('gut_top',1500,60),('gut_bot',1500,215),('arch',1180,972),('cart_top',1270,640),('cart_L',1205,690),('cart_R',1390,790),('cart_bot',1330,1010)]: f(n,x,y)
