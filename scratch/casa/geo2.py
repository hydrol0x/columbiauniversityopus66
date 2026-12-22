from geo import *
import numpy as np
# belvedere eave tips: x, half length L about y=4.675, z
A=(860,507); B=(1297,797)
f=lambda v:(cal.proj([[v[0],4.675+v[1],v[2]],[v[0],4.675-v[1],v[2]]],p)-np.array([A,B])).ravel()
s=least_squares(f,[149,6.3,71]); print('eave tips x,L,z',np.round(s.x,2),np.round(s.fun,1))
# pier outer corners: x,L with free z's
f=lambda v:(cal.proj([[v[0],4.675+v[1],v[2]],[v[0],4.675-v[1],v[3]]],p)-np.array([(869.5,721),(1236,839)])).ravel()
s=least_squares(f,[149.5,5.3,67,67]); print('pier outer x,L,z,z',np.round(s.x,2),np.round(s.fun,1)); xb=s.x[0]
def on(uv,x): return least_squares(lambda v:(cal.proj([[x,19.75-v[0],v[1]]],p)[0]-uv),[12,68]).x
for x in (xb,149.6):
    print('plane',round(x,2)); 
    for n,uv in dict(innerL=(893,735),c1=(961,780),c2=(1036.8,823),c3=(1106,862),c4=(1169.5,898),innerR=(1221,839),cap1=(960.5,682),cap2=(1030,727),cap3=(1096,770),cap4=(1160,812),crown1=(918,621),crown2=(985,665),rail1=(897,725)).items(): print('  ',n,np.round(on(uv,x),2))
for x in (149.0,149.6,150.2):
    print('dormer plane',x,{n:list(np.round(on(uv,x),2)) for n,uv in dict(tl=(728.6,584.5),tr=(799,625),tipL=(733,559.5),tipR=(813,612),winTL=(742,615),winBR=(790,672),r_tl=(1140/2+640,430)).items()})
