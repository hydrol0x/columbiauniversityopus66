from pnp import *
c=load(1842)
print('video edge (289,230)->(139,555); grey band ~12px left')
for n,(x,y) in dict(Eblock=(-55.2,-243.85),towerNE=(-51.0,-245),t2=(-53,-245),t3=(-54.2,-245),t4=(-55.2,-250.5),t5=(-54.4,-250.5)).items():
    print(n,[np.round(proj([[x,y,z]],c)[0],1).tolist() for z in (87.66,75,60,50)])
for s in (1812,1820): print(s,load(s)[:3])
c=load(1822); print('1822',{n:[np.round(proj([[x,y,z]],c)[0],1).tolist() for z in (60,45)] for n,(x,y) in dict(Eblock=(-55.2,-243.85),towerNE=(-51.0,-245),e2=(-55.2,-250.5),e3=(-55.2,-259)).items()})
