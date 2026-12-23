from m import *
xc=-31.515
# plane C = centre wall plane (recess +..?). find off so columns are symmetric
for off in (0.5,1.0,1.5,2.0,2.5,3.0):
    a=m('A','C',1645.5,2650,off); b=m('A','C',1786,2650,off); print(off,a,b,'mean',round((a[0]+b[0])/2-xc,2),'half',round((b[0]-a[0])/2,2))
