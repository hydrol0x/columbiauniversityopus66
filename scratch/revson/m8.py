from gp import *
k=dict(sc=1.9,ox=0,oy=0)
for n,u,v in [('far top',860,186),('far bot',883,349),('sipa tower R edge base?',326,400),('raised lawn L',455,520),('raised lawn R wall',745,480),('corner wall base',770,550)]: print(n,VX(1104,u,v,195.8,**k),VY(1104,u,v,-17.6,**k),G(1104,u,v,48.4,**k))
