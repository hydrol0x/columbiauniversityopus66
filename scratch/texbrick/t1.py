import sys; from sim import *; import bstat
old=Sheet('/home/user/columbiauniversityopus66/assets/textures',0); new=Sheet('tx',0)
O=(1.59,(5,124),MUL[0]); Nw=(1.770,(6,128),MUL[0])
blur=lambda p,s:cv2.GaussianBlur(p.astype(np.float32),(0,0),s)
F=bstat.film(760)[60:280,585:638]; F2=bstat.film(756)[150:300,285:375]; F3=bstat.film(756)[230:320,285:375]
for nm,A in (('old',(old,)+O),('new',(new,)+Nw)):
    a=wall(*A,.0632/9.05,.37*2,1.52); print(nm,'760',bstat.stats(show(blur(a,.7),.095),9.05*A[1]*(1000/ (24 if nm=='old' else 28))/63.2))
    a=wall(*A,.0632/4.15,.45*3.4*1.5,2.3); print(nm,'756',bstat.stats(show(blur(a,.7),.095),4.15*A[1]*(1000/ (24 if nm=='old' else 28))/63.2))
print('film760',bstat.stats(F,9.05)); print('film756',bstat.stats(F2,4.1)); print('film756low',bstat.stats(F3,4.3))
a=wall(new,*Nw,.0007,.9,.65); b=wall(old,*O,.0007,.9,.65); cv2.imwrite('near.jpg',np.vstack([show(b,.10,cast=(1.12,.92,1.12)),show(a,.10,cast=(1.12,.92,1.12))]))
fa=bstat.film(760)[120:290,500:640]; k=5; w=wall(new,*Nw,.0632/9.05,140*.0632/9.05,170*.0632/9.05); o=wall(old,*O,.0632/9.05,140*.0632/9.05,170*.0632/9.05); m=lambda p:cv2.resize(show(blur(p,.7),.085,cast=(1.18,.9,1.15)),None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC); cv2.imwrite('mid.jpg',np.hstack([cv2.resize(fa,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC),m(w),m(o)]))
