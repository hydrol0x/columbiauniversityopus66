import sys; sys.path.insert(0,'.')
from pnp import *
from run7 import J,zb
U=dict(P=.815,t=.489); j=lambda k:J[k](U)
yi,yp=-137.05,-138.67; ym=-137.05+.2+.44-.14; W=lambda k:[-113.6,-109.3,-105.0,-100.8,-96.5][k-1]
def go(s,pts,c0):
    x=solve(pts,c0); from addpose import add; add(s,x); return x
p20=[('zb',(None,110.5),[-95.95,yi,zb]),('zb2',(None,114),[-97.18,yi,zb]),('W5 E head',(274,122),[-95.82,yi,45.3]),('W5 W head',(250,126.5),[-97.18,yi,45.3]),('W5 E j8',(274.5,188),[-95.82,yi,j(8)]),('W5 W j8',(250.5,189),[-97.18,yi,j(8)]),
 ('j2',(250,135),[-97.18,yi,j(2)]),('j4',(250,151),[-97.18,yi,j(4)]),('j6',(250,169),[-97.18,yi,j(6)]),('m5',(273,60),[-96.5,ym,48.2]),('m4',(213,75),[-100.8,ym,48.2]),('m3',(168,None),[-105,ym,48.7]),
 ('ZA wall',(None,74),[-97.18,yi,47.60])]
p20=[(n,uv,P) for n,uv,P in p20]
if __name__=='__main__': go(1920,p20,[-84,-149,42.2,130,8,0])
