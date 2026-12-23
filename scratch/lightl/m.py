import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/lightl'); from lab import *
D='/tmp/claude-0/s/948675706019/scratchpad/lightl/'+sys.argv[1]+'/'
B={'n1_butlerlawn':dict(sky=(5,5,130,60),base=(420,240,520,285),top=(300,90,420,100),lawn=(200,420,600,520),path=(60,400,140,470),win=(430,90,450,180)),
'n4_steps':dict(sky=(200,20,800,150),butler=(350,232,480,236),lawn=(180,410,300,440),steps=(560,450,700,500)),
'n5_plaza':dict(sky=(200,20,700,150),brick=(300,480,420,520),plaza=(720,430,800,450),butler=(180,265,370,275),dodgebrick=(755,170,840,190)),
'n2_west':dict(brick=(600,440,800,520)),'n6_walk':dict(sky=(250,200,320,240),path=(560,430,800,500)),'n7_low':dict(sky=(100,40,400,120),front=(420,200,560,210),steps=(100,370,300,430)),
'n3_ovdusk':dict(sky=(200,20,800,150),plaza=(200,370,360,395),steps=(500,440,900,460)),'n9_dusk':dict(sky=(200,20,800,150),path=(100,470,200,500),lawn=(400,450,600,520)),
'p20':dict(sky=(50,50,900,250),stone=(110,330,250,345)),'p22':dict(sky=(50,50,900,200)),'p48':dict(sky=(50,20,900,120),butler=(160,190,360,196))}
for k,b in B.items():
    im=cv2.imread(D+k+'.jpg')
    if im is not None: print('%-13s'%k,pct(im),'|',' | '.join(a+' '+lab(im,q) for a,q in b.items()))
