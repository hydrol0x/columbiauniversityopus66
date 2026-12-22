from pnp import *
for z in (43.5,44,44.5):
    print(z,'1812',[np.round(on(p,load(1812),2,z),1)[:2].tolist() for p in ((666,272),(1091,365))],'1820',np.round(on((1208,308),load(1820),2,z),1)[:2].tolist(),'1962 lamp', np.round(on((482,20),load(1962),2,z),1)[:2].tolist(), '1960 lamp',np.round(on((283,157),load(1960),2,z),1)[:2].tolist(),'2028',np.round(on((370,1),load(2028),2,z),1)[:2].tolist())
