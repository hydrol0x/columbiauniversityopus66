import sys; sys.path.insert(0,'.')
from pnp import *
import addpose
X=-117.73; c=[-124.715,-128.985,-133.255]; h=.665
P=[]
for i,(un,us,hn,hs,sn,ss) in enumerate(((32.8,44.6,115,121,174.5,174),(62,70,133,136,178.5,178),(82.3,87.4,145,147,183,182.5))):
    P+=[('w%dN h'%i,(un,hn),[X,c[i]+h,45.55]),('w%dS h'%i,(us,hs),[X,c[i]-h,45.55]),('w%dN s'%i,(un-.6,sn),[X,c[i]+h,42.95]),('w%dS s'%i,(us-.6,ss),[X,c[i]-h,42.95])]
P+=[('drip a',(20,77),[X-.12,None,0])][:0]
P+=[('S corner',(92.5,None),[-117.53,-136.85,49.])]
best=None
for y0 in (-104,-110,-116):
    x=solve(P,[-125,y0,41.5,-80,3,0],show=False); 
    r=solve(P,list(x[:6]),show=(y0==-116)); print(y0,r.round(2))
addpose.add(10,r)
