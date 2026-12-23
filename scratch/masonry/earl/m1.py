from wall import *
P=load('drone2'); k='290'; s=3000/2576
def L(x,y): return (0+380*s+x*1.034/2.2, 588+y*1.034/2.2)
def R(x,y): return (0+380*s+x*1.034/2.2-0, 588+480*s+y*1.034/2.2)
A=6.36
for n,p,y in [('pier corner top',L(970,118),-A),('pier corner cap top',L(960,8),-A),('pier R edge(recess) at 700',L(845,700),-A),('lintel up R top',L(780,108),-A+.13),('lintel up R bot',L(782,215),-A+.13),('lintel up L top',L(565,190),-A+.13),('lintel up L bot',L(567,292),-A+.13),('win R jamb',L(785,600),-A+.15),('win L jamb',L(600,600),-A+.15),('frame L back',L(705,600),-A+.45),('pil R edge',L(470,500),-A+.0),('pil L edge',L(340,500),-A+.15),('pil cap R bottom',L(480,325),-A),('pil cap R top',L(475,155),-A-.1),
 ('sill up R top',R(2088-1288,240),-A+.07),('sill up R bot',R(2095-1288,362),-A+.07),('sill up L top',R(1888-1288,240),-A+.07),('sill up L bot',R(1888-1288,340),-A+.07),('tablet R top',R(2090-1288,515),-A+.10),('tablet R bot',R(2095-1288,760),-A+.10),('tablet L top',R(1912-1288,485),-A+.10),('tablet L bot',R(1912-1288,710),-A+.1),('lint lo R top',R(2128-1288,925),-A+.13),('lint lo R bot',R(2133-1288,1060),-A+.13),('lint lo L top',R(1908-1288,855),-A+.13),('lint lo L bot',R(1912-1288,980),-A+.13),('win lo L',R(1935-1288,1100),-A+.15)]:
    print(f'{n:28}',hit(P,k,p,(0,y,0),(0,1,0)))
