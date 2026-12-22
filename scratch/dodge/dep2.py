from ov import *
for sec in (46,2152):
  for z,dl in ((44.2,(0,)),(49,(-1.5,-1,-.5,0))):
    for d in dl:
        px,zz=V.project(np.array([(-86.42+o,-88.85-d,z) for o in (-14.6,-9.55,-4.8,0,4.8,9.55,14.6)]),P[str(sec)],V.K1); print(sec,z,d,['%.1f'%u if q>0 else '-' for (u,v),q in zip(px,zz)])
