from pnp import *
rec=-.30
F={0:1.77,1:7.435,2:12.585,3:17.06}
raw=[(1,27.74,615,757),(1,30.41,729,775),(1,33.09,852,795),(1,42.24,1216,850),(1,22.77,362,720),(2,27.74,646,545),(2,30.41,758,568),(2,33.09,870,593),(2,42.24,1228,663),(2,22.77,408,497),(0,27.74,577,1010),(0,30.41,700,1020),(0,33.09,826,1032),(0,42.24,1205,1070),(0,22.77,308,982),(3,27.74,670,370),(3,30.41,782,392),(3,33.09,890,423),(3,42.24,1240,505)]
pts=[(('W',s,F[t]+(.06 if (t==3 and s==30.41) else 0),0 if s>34.6 else rec),(x/5,y/5)) for t,s,x,y in raw]
c,e=solve(pts,[-166,42,-4,-18,6,0]); print('cam rel zf',np.round(c,3)); print('err px',np.round(e,2), 'median',np.median(e))
P=lambda *a: np.round(proj(np.array([face(*a)],float),c)[0]*5)
import itertools
# invert: srA pixel -> z on W face plane at given s
def zat(s,out,y):
    a,b=-9.,22.
    for _ in range(60):
        m=(a+b)/2
        if proj(np.array([face('W',s,m,out)],float),c)[0][1]*5>y: a=m
        else: b=m
    return round((a+b)/2,2)
print('base win P top/bottom', zat(30.41,.0,1243), zat(30.41,.0,1298)); print('ledge1',zat(33,.25,1130),zat(33,.25,1137),'ledge2 bottom',zat(33,.3,1180),zat(33,.3,1192),'door top',zat(22.77,0,1215),'green lamp',zat(20,0,1193)); print('mid base win N 33.09',zat(33.09,0,1248),'pav base win', zat(42.24,.3,1262),zat(37.9,.3,1258))
print('cornice bottom/top at S corner', zat(45.5,.5,470), zat(45.5,.55,440),'belt', zat(45,0,560), zat(45,0,590))
for s in (30.41,): print('where base wide win sides', [P('W',30.41+d,-3.5,0) for d in (-.8,.8)])
print('corner', P('W',45.54,12,0), P('W',45.54,3,0))
print('door sides',[P('W',22.77+d,-3.5,.0) for d in (-1,1)])
