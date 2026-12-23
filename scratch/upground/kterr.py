import sys,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/upground')
import ortho as O; from scipy.optimize import least_squares
from ortho import v,cam,L
def P(c,p,f='tour'):
    v.W,v.H=3840,2160; v.FOV,v.K1,v.K2=L.get(f,[55.5,-.08,.01]); B=np.array(v.basis(c[3],c[4],c[5])); q=(np.array(p,float)-c[:3])@B.T; F=v.focal(55.5); x=q[...,0]/q[...,2]; y=q[...,1]/q[...,2]; r=x*x+y*y; k=1+v.K1*r+v.K2*r*r; return np.stack([x*k*F+1920,y*k*F+1080],-1)
def solve(t,K,sg=(3,3,.6,.6,.4,.4)):
    c0=np.array(cam('tour',t),float); c0=np.array([*c0[:5],c0[6]]); X=np.array([k[0] for k in K]); U=np.array([k[1] for k in K])
    r=least_squares(lambda d:np.concatenate([((P(c0+d,X)-U)/4).ravel(),d/np.array(sg)]),np.zeros(6)); c=c0+r.x; print(t,'d',r.x.round(2),'res px',(P(c,X)-U).round(1).tolist()); return c
def ground(c,uv,z):      # where the ray through a pixel meets height z
    r=least_squares(lambda q:P(c,[q[0],q[1],z])-np.array(uv),[c[0]-8*np.cos(0),c[1]+3],x_scale=1); return r.x.round(2)
if __name__=='__main__':
    h=.66; z3=46.25
    A=[((94.9-h,-61.42-h,z3),(2634.4,1526.4)),((94.9+h,-61.42-h,z3),(2776,1572)),((77.5-h,-61.45-h,46.2),(2012,1301.6)),((77.5+h,-61.45-h,46.2),(2034,1306)),((77.5+h,-61.45+h,46.2),(2122.4,1308))]
    c=solve(1214,A); print('cam',c.round(2))
    for n,uv,z in (('n1 near',(2532,1530.4),46.24),('n1 far',(2572,1512),46.24),('n2 near',(2288,1405.6),46.2),('n2 far',(2260,1398.4),46.2),('n3 near',(2112,1344),46.2),('n3 far',(2096,1340.8),46.2),('n4 near',(2032,1311),46.2),('ramp foot a',(1300+160/1.25,1200+498/1.25),46.24),('ramp foot b',(1300+222/1.25,1200+385/1.25),46.24),('lamp foot',(2636,1402),45.5),('cover a',(1300+845/1.25,1200+320/1.25),46.2),('cover b',(1300+1113/1.25,1200+329/1.25),46.2),('cover c',(1300+728/1.25,1200+214/1.25),46.2),('cover d',(1300+920/1.25,1200+218/1.25),46.2),('steps corner',(1300+1480/1.25,1200+272/1.25),45.9)): print(n,ground(c,uv,z))
    B=[((72.65-h,-61.4-h,46.2),(2525,1600)),((72.65+h,-61.4-h,46.2),(2640,1643.75)),((77.5-h,-61.45-h,46.2),(3475,1931))]
    c=solve(1230,B); print('cam',c.round(2))
    F=lambda X,Y:(1500+X/.8,1300+(Y-500)/.8)
    for n,q in (('W near',(815,787)),('W far',(805,733)),('W near left',(300,793)),('W far left',(300,747)),('bin1',(1035,853)),('bin2',(1160,893)),('bin3',(1312,950)),('planter1 L',(598,730)),('planter1 R',(742,750)),('planter2 L',(450,650)),('planter2 R',(530,645)),('planter3 L',(355,600)),('drain',(868,955)),('drain2',(485,703))): print(n,ground(c,F(*q),46.2))
