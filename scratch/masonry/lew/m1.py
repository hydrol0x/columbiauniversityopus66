import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/masonry/earl')
import wall; from wall import *
wall.XC=wall.YC=0
P=load('drone2')
def K(n): return n if n in P else str(n)
XW,YN=-117.6,-16.92
def r1(x,y): return 204,(3140+x*.56,1290+y*.56)
def r2(x,y): return 204,(1820+(x-1000)*.56,1410+y*.56)
def r3(x,y): return 202,(2750+x*.42,892.5+(y-750)*.42)
def r4(x,y): return 202,(2970+(x-1000)*.42,602.5+(y-750)*.42)
def W(n,q,d=0): k,uv=q; h=hit(P,K(k),uv,(XW-d,0,0),(1,0,0)); print('%-14s s %.2f z %.2f'%(n,YN-h[1],h[2]))
def N(n,q,d=0): k,uv=q; h=hit(P,K(k),uv,(0,YN+d,0),(0,1,0)); print('%-14s n %.2f z %.2f'%(n,-100-h[0],h[2]))
print('-- W 204 (s from north end)')
for n,q in dict(belt_top=r1(900,235),key_top=r1(900,250),key_bot=r1(900,278),frz_bot=r1(890,300),win_top=r1(955,320),winL=r1(918,340),winR=r1(985,320),sill_t=r1(940,625),q1t=r1(740,390),pavcorner=r1(765,310),quoinL_l=r1(697,420),quoinL_r=r1(778,420),attic_l=r1(890,60),block=r1(910,55)).items(): W(n,q)
print('-- W 202 r3')
q=r3
for n,p in dict(w1L=(45,940),w1R=(165,930),w1gL=(68,968),w1gR=(135,962),w1top=(105,905),w1sill=(105,1255),sillbot=(105,1295),qA_top1=(230,893),quA=[(230,h) for h in ()] ,w2L=(556,870),w2R=(663,850),w2top=(612,840),w2sillT=(612,1150),w2sillB=(612,1180),h2top=(612,1220),h2bot=(612,1265),w3L=(706,838),w3R=(810,828),keyL=(585,850),keyR=(645,845)).items():
    if isinstance(p,tuple): W(n,q(*p))
print('quoin joints right strip')
for y in (832,868,905,941,975,1010,1046,1082,1118,1153,1190,1225,1262,1298,1335,1372,1408,1445): W('',q(870,y))
print('teeth'); 
for x,y in ((830,850),(910,850),(840,888),(898,888),(192,1000),(243,1000),(205,960),(482,900),(525,900),(482,935),(512,935)): W('%d'%x,q(x,y))
print('key groups')
for x,y in ((5,845),(60,845),(140,825),(192,822),(528,785),(575,782),(640,765),(722,760)): W('%d'%x,q(x,y))
W('keytop',q(690,752)); W('keybot',q(690,783)); W('belttop',q(690,740)); W('beltbot',q(690,815))
print('-- N 204 r2')
q=r2
for n,p in dict(pan1L=(1125,420),pan1R=(1338,480),pan1T=(1230,385),pan1B=(1230,620),in1L=(1150,430),in1R=(1315,480),in1T=(1230,410),in1B=(1230,585),brickL=(1118,500),brickR=(1345,560),brickB=(1230,650),jamb1=(1395,560),frL=(1405,560),glL=(1425,560),glR=(1545,590),glT=(1480,450),glB=(1480,650),frR=(1565,600),pan2L=(1590,560),pan2R=(1835,620),pan2T=(1710,495),keyL=(1095,680),keyT=(1200,672),keyB=(1200,715),keyT0=(1100,655),keyB0=(1100,695),belt=(1200,640),bl1=(1100,320),bl2=(1180,335),bl3=(1250,352),bl4=(1330,375),blk5=(1410,395),bl6=(1487,420),cor_b=(1200,325),cor_t=(1200,300)).items(): N(n,q(*p))
print('rim, 1.1 out')
for n,p in dict(a1=(1085,150),a2=(1160,170),a3=(1235,185),a4=(1312,205),a5=(1388,215),a6=(1465,245),a7=(1550,255),a8=(1640,290),a9=(1735,300),a10=(1822,335),a11=(1920,340),post1=(1095,220),post2=(1240,250),post3=(1395,300),post4=(1560,345),post5=(1745,395),post6=(1935,450),facetop=(1240,205),facebot=(1240,300),lip=(1240,320),stonebot=(1240,350)).items(): N(n,q(*p),1.12)
import numpy as np
# roof slope north: seams along eave z about 66.9, take plane of slope: from eave (y=-16.0,z=66.8) to ridge (y=-26.4,z=71.4)
s=np.array([0,71.4-66.8,-26.4+16.0]); n=np.array([0,10.4,4.6]); n=n/np.linalg.norm(n)
def Rf(p): k,uv=q(*p); h=hit(P,K(k),uv,(0,-16.0,66.8),tuple(n)); return h
print('N seams at y=100 row'); print([ (round(-100-Rf((x,y))[0],2),round(float(Rf((x,y))[1]),2)) for x,y in ((1090,85),(1155,105),(1225,120),(1292,143),(1370,160),(1447,175),(1525,200),(1610,215))])
print('hatch',[tuple(Rf(p).tolist()) for p in ((1478,28),(1785,85),(1865,0))])
print('W slope seams 202')
ns=np.array([-(71.4-66.8),0,(-108.8+118.5)]); ns=ns/np.linalg.norm(ns)
def Rw(uv,k=202): return hit(P,K(k),uv,(-118.5,0,66.8),tuple(ns))
def z3(x,y): return (2960+x*.2,655+(y-750)*.2)
print([round(float(YN-Rw(z3(x,y))[1]),2) for x,y in ((600,1010),(633,1010),(668,1010),(700,1010),(735,1010),(770,1010),(803,1010))])
def z1b(x,y): return (3140+x*.56,1290+y*.56)
print('204',[round(float(YN-Rw(z1b(x,y),204)[1]),2) for x,y in ((20,150),(62,150),(105,150),(148,150),(190,150),(232,150),(275,150),(318,150))])
def z4(x,y): return (3460+(x-1000)*.2,1275+(y-750)*.2)
print('ch')
