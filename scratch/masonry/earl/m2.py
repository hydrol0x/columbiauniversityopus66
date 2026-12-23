from wall import *
P=load('drone2'); k='290'; s=3000/2576; print(P[k][:3])
def L(x,y): return (0+380*s+x*1.034/2.2, 588+y*1.034/2.2)
def R(x,y): return (0+380*s+x*1.034/2.2-0, 588+480*s+y*1.034/2.2)
A=6.36
for n,p,y in [('pier W edge under cap',L(835,170),-A),('pier W edge low',R(882,600),-A),('pil E edge up',L(452,330),-A),('pil E edge low',R(1770-1288,600),-A),('pil E foot of return up',L(490,400),-A+.15),('pil E foot return low',R(1810-1288,600),-A+.15),('pil W edge up',L(335,330),-A),('win2 R jamb up',L(325,600),-A+.15),('win2 R low',R(1645-1288,900),-A+.15),('win2 L low',R(1540-1288,900),-A+.15),('win2 L up',L(205,800),-A+.15),
  ('lint2 L',L(185,350),-A+.13),('lint2 R',L(335,300),-A+.13)]: print(f'{n:28}',hit(P,k,p,(0,y,0),(0,1,0)))
print()
D=.10
for n,p,y in [('W pier E edge low',R(1410-1288,600),-A),('W pier E foot',R(1447-1288,600),-A+D),('W pier up E',L(62,330),-A),('W pier W edge cap',L(2,370),-A),('arm end up?',L(2,390),-A)]: print(f'{n:28}',hit(P,k,p,(0,y,0),(0,1,0)))
