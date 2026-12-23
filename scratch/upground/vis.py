from ac import *
def P(t,U,V,z=46.52):
    o,d=dray('tour',str(t),U,V); o=np.array(o[:3],float); d=np.array(d); s=(z-o[2])/d[2]; return (o+d*s).round(2)[:2].tolist()
def crop(t,x0,y0,k,pts,z=46.52):
    for n,x,y in pts: print(t,n,P(t,2*(x0+x/k),2*(y0+y/k),z))
