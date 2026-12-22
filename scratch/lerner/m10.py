from pnp import *
h=1280/960
def g(k,z,*p): c=load(k); return [tuple(round(float(q),2) for q in on(a,c,2,z)[:2]) for a in p]
print('1966 pole base',g(1966,38.95,(885*h,445*h)),'small rail feet',g(1966,38.85,(760*h,435*h),(790*h,430*h)),'block foot',g(1966,38.9,(800*h,415*h),(872*h,415*h)))
c=load(1966); b=on((885*h,445*h),c,2,38.95); print('pole top z', on((880*h,140*h),c,1,b[1]))
