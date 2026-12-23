import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/upground')
from ln import *
def solve(t,C,g,sg=(6,6,.08,15,6,3)):
    c0=np.array(g,float); A=np.array([a for a,u in C],float)
    def e(c): p=P(c,A); return np.array([[p[i][0]-u[0],0 if u[1] is None else p[i][1]-u[1]] for i,(a,u) in enumerate(C)])
    f=lambda d: np.concatenate([(e(c0+d)/4).ravel(),d/np.array(sg)])
    r=least_squares(f,np.zeros(6),loss='soft_l1'); c=c0+r.x; print(t,'cam',c.round(2),e(c).round(0).tolist()); return c
def c1(cx,cy,w): h=w*.5625; x0=cx-w/2; y0=cy-h/2; return lambda a,b: (x0+a*w/960,y0+b*w/960)
if __name__=='__main__':
    a=c1(1900,1500,1100); b=c1(3300,1650,900)
    c=solve(446,[((-47.16,61.965,47.27),a(260,405)),((-50.22,61.965,47.27),b(535,280)),((-47.25,61.875,47.17),a(300,440)),((-50.13,61.875,47.17),b(470,335)),((-45.7,38.7,47.5),(a(552,0)[0],None)),((-45.7,42.6,47.5),(a(518,0)[0],None))],[-47.9,66.1,47.85,-85,8,.6])
    k=c1(800,1700,1600)
    for n,p,z in [('band start S',(75,258),46.2),('band start N',(150,258),46.2),('band mid N',(400,287),46.2),('band mid S',(400,301),46.2),('band N',(640,306),46.2),('band S',(640,322),46.2),('band end N',(880,308),46.2),('band end S',(890,331),46.2),('kerb corner',(740,290),46.2),('hedge film corner',(775,285),46.25),('lawn kerb a',(0,258),46.2),('lawn kerb b',(400,212),46.2),('lawn kerb c',(770,167),46.2),('bench leg L',(893,355),46.2),('bench seat',(838,255),46.65)]: print(n,onz(c,k(*p),z))
    for n,p,z in [('bench C seat W?',(37,433),46.65),('strip S edge',(0,525),46.2),('strip N edge',(60,495),46.2)]: print(n,onz(c,a(*p),z))
    for n,p,z in [('bench B seat',(640,325),46.65),('strip S edge',(840,460),46.2),('strip N edge',(560,432),46.2),('strip S edge 2',(500,463),46.2),('pot base',(862,472),46.2),('pot rim',(790,255),46.85),('leg B',(520,505),46.2)]: print(n,onz(c,b(*p),z))
