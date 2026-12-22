import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/earl')
from ph3 import *
p=np.load('/tmp/claude-0/s/948675706019/scratchpad/earl/ph3.npy'); c=Cam(p); k=.586
def L(x,y): return 2560+k*x,1720+k*y
def R(x,y): return 2820+k*(x-682.5),1720+k*y
def E(n,q,x): r=c.on(0,x-86.5,*q); print('E %-34s y %.2f z %.2f'%(n,r[1]-.4,r[2]))
def S(n,q,y): r=c.on(1,y+.4,*q); print('S %-34s x %.2f z %.2f'%(n,r[0]+86.5,r[2]))
if __name__=='__main__':
    P=17.97; D=.10
    for n,q,x in [('step1 (E->?)',L(604,900),17.82),('step2',L(643,900),17.97),('win1 frame R',R(1222,600),P-D+.3),('win1 reveal/recess edge R?',R(1247,600),P-D),('pier1 L',R(1292,900),P),('door bay pier L edge',R(1746,900),P),('sill R end mid',R(1746,780),P),('win mid R jamb',R(1652,600),P-D),('win mid frame R',R(1637,600),P-D+.3),('win1 lo jamb',R(1247,1150),P-D),('win1 lo sill top',R(1200,1490),P),('win1 lo sill bot',R(1200,1527),P),('sill1 up top',R(1285,735),P),('sill1 up bot',R(1285,775),P),('tablet R',R(1248,880),P),('tablet top',R(1248,825),P),('tablet bot',R(1248,922),P),('raised R',R(1236,870),P),('lint lo top',R(1287,975),P),('lint lo bot',R(1287,1020),P),('win up head',R(1220,302),P-D),('win3 jamb R',R(2042,600),P-D),('win3 pier L',R(2112,900),P),('pier cap mid top',R(1265,225),P+.1),('pier cap bot',R(1350,300),P),('text panel top',R(1745,798),P),('text panel bot',R(1745,958),P),('door cornice top',R(1748,968),P+.1),('stone jamb R out',R(1750,1150),P),('stone jamb R in',R(1698,1150),P),('stone jamb L in side deep',R(1663,1150),P-.35),('door opening top',R(1690,1040),P),('door wood R',R(1770,1400),P+.2),('wood cornice top',R(1780,1205),P+.3),('antae cap?',L(643,280),P),
       ('E frieze taenia',L(465,90),17.82),('corner cap bot',L(465,272),17.82),('corner cap top',L(462,200),17.92),('base mould top',L(465,1562),17.82),('base bot',L(465,1600),17.87)]: E(n,q,x)
    A=-6.36
    for n,q,y in [('corner',L(465,900),A),('pier W edge low',L(388,1250),A),('pier W edge cap',L(408,290),A),('win1 R jamb up',L(375,600),A+D),('win1 L jamb up',L(288,600),A+D),('win1 frame L',L(330,600),A+D+.3),('win1 lo R',L(376,1250),A+D),('win1 lo L',L(302,1250),A+D),('win1 lo frame L',L(343,1250),A+D+.3),('lint R',L(383,1000),A+D),('lint L',L(286,1030),A+D),('sill R',L(376,790),A+D),('sill L',L(286,800),A+D),('tab R',L(371,860),A+D),('tab L',L(292,880),A+D),('pil E',L(248,1300),A),('pil E 2',L(240,1300),A),('pil W',L(165,1300),A),('win2 R',L(152,1300),A+D),('win2 L',L(90,1300),A+D),('win2 frame L',L(128,1300),A+D+.3),('line 42',L(42,1400),A),('margin line 385',L(385,900),A+D),('margin line 283',L(283,900),A+D),
       ('Lint up top',L(380,285),A+D),('lint up bot',L(378,325),A+D)]: S(n,q,y)
