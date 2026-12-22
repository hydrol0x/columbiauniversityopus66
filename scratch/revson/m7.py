from gp import *
k=dict(sc=1.,ox=0,oy=0)
for n,u,v in [('top',515,73),('disc L',500,157),('disc R',537,157),('left',461,115),('right',565,145),('col L',510,175),('col R',533,175),('col under L',516,220),('col under R',534,220),('canopy top R',617,190),('door pier',470,235)]: print(n,VX(1012,u,v,157.6,**k))
