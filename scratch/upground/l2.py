import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/upground')
from ln import *
c=cam('tour',446); c=np.array([*c[:5],c[6]],float)
def k(a,b): return (a*1.6667,1250+b*1.6667)
for n,p,z in [('band start S',(75,258),46.2),('band start N',(150,258),46.2),('band mid N',(400,287),46.2),('band mid S',(400,301),46.2),('band N',(640,306),46.2),('band S',(640,322),46.2),('band end N',(880,308),46.2),('band end S',(890,331),46.2),('kerb corner',(740,290),46.2),('hedge film corner',(775,285),46.25),('lawn kerb a',(0,258),46.2),('lawn kerb b',(400,212),46.2),('lawn kerb c',(770,167),46.2),('bench leg L',(893,355),46.2),('bench seat',(838,255),46.65),('ped foot NE?',(0,0),46.2)]:
    print(n,onz(c,k(*p),z))
print('ped NE foot', P(c,np.array([[-47.165,61.96,46.2],[-47.2,61.9,47.37],[-50.2,61.96,46.2]])).round(0))
def solve(t,C,g,sg=(6,6,.06,12,6,3)):
    c0=np.array(g,float)
    def f(d): c=c0+d; return np.concatenate([((P(c,np.array([a for a,u in C],float))-np.array([u for a,u in C]))/4).ravel(),d/np.array(sg)])
    r=least_squares(f,np.zeros(6),loss='soft_l1'); c=c0+r.x; print(t,c.round(2),((P(c,np.array([a for a,u in C],float))-np.array([u for a,u in C]))).round(0).tolist()); return c
