from w8 import *
R=lambda f,t,p:(lambda c,d:(np.array(c[:3],float),d/np.linalg.norm(d)))(*dray(f,t,*p))
k=3840/812
a=R('feb21','384',(735*k,(752-457)*k)); print(a[0].round(2),a[1].round(3))
for d in (12,15,18,20,22,24): print(d,(a[0]+a[1]*d).round(2))
