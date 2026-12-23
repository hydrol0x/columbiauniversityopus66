from tri import *
tri('lamp N',[('tour:1040',3819,1034),('tour:1182',968,1400),('tour:1060',1760,1695),('tour:1196',2430,1378)])
tri('lamp S',[('tour:1040',3638,988),('tour:1182',840,1388),('tour:1060',1615,1675)])
for z in (43.0,43.3,43.6): print(z,[[round(x) for x in v.project(np.array([p]),cam('tour:1040'))[0][0]] for p in ((116.4,-112.5,z),(116.4,-113.2,z),(116.4,-114,z))])
