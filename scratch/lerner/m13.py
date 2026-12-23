from pnp import *
f=4/3
for z in (39.55,39.75,39.95): print(z,'1982 rail tops',[np.round(on(p,load(1982),2,z),2)[:2].tolist() for p in ((651,626),(764,582))],'1966',[np.round(on(p,load(1966),2,z),2)[:2].tolist() for p in ((960+215/4.69,150+1640/4.16-0),(960+390/4.69*1.126,150+1435*1.126/4.69))])
