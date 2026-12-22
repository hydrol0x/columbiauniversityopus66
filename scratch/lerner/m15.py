from pnp import *
c=load(1822); k=5.6
for n,x in dict(leftedge=100,s1=200,s2=285,brick=340,lernerSE=540).items():
    print('1822',n,[np.round(on((560+x/k,200),c,1,y),2)[:1].tolist() for y in (-241.82,-243.85,-250,-260)])
print('drum',[np.round(on((560+x/k,2060/k),c,1,-242.5),2).tolist() for x in (150,540)])
print('dash rows z @y-243.85',[round(float(on((560+285/k,y/k),c,1,-243.85)[2]),2) for y in (100,365,605,850,1095,1340,1580,1950)])
c=load(144)
print('144',[np.round(on((780+x/2.968,220+300/2.968),c,1,y),2)[:1].tolist() for x in (22,62,75) for y in (-243.85,-250)])
