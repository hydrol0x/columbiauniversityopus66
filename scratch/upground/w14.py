from w8 import *
import math
R=lambda f,t,p:(lambda c,d:(np.array(c[:3],float),d/np.linalg.norm(d)))(*dray(f,t,*p))
o,d=R('feb21','388',(2000+862*1400/1288,1456+330*788/725)); 
for x in (-62,-66,-70,-75,-80,-85,-90): t=(x-o[0])/d[0]; print('twig',x,(o+d*t).round(2))
def onz(r,z): o,d=r; t=(z-o[2])/d[2]; return (o+d*t).round(2)[:2]
def F(x,y,row): return (x*3840/812,(y-row)*3840/812)
print('our film corner', onz(R('feb21','346',F(378,1335,914)),46.2), onz(R('feb21','344',F(500,825,457)),46.2))
