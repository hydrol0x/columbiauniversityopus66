from cal import *
e=lambda x,y:('drone1:256',280+x/2.142857,1330+y/2.142857); t1=lambda x,y,s=1092:(f'tour:{s}',x*2.13333,y*2.13333)
for n,a,b,c in (('trough bottom',e(1180,1192),t1(1200,702),t1(1137,712,1094)),('foot fin2 N front',e(1310,820),t1(0,0),None),):
    if c: print(n,meet(a,b,c),meet(a,b),meet(b,c))
print('gallery corner low front W', meet(e(680,865),t1(1190,405),t1(1065,345,1094)), meet(t1(1190,405),t1(1065,345,1094)))
print('gal cheek low front', meet(e(725,835),t1(1215,395),t1(1093,320,1094)), meet(t1(1215,395),t1(1093,320,1094)))
t5=lambda a,b:('tour:1092',2550+a/1.3178,b/1.3178)
print('fin1 W foot front-S corner 256',e(1212,860), 'vs 1092'); 
for a,b in ((e(1212,860),t5(225,765)),(e(1309,820),t5(585,655)),(e(1404,781),t5(1028,520))): print(meet(a,b), on(a[0],a[1],a[2],'x',161.9), on(b[0],b[1],b[2],'x',161.9))
print(cam('tour:1092'),cam('drone1:256'))
print('casa roof etc: px of LoD Casa corners in both')
