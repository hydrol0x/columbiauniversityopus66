from ov import *
off=[-11.95,-7.17,-2.4,2.4,7.17,11.95]
for sec,box,z in ((46,(300,0),50.5),(48,(0,0),50.5),(2152,(280,0),54),(2122,(200,0),54),(2174,(300,0),50),(2164,(0,0),50),(2172,(0,0),50)):
    for d in (-1,-.5,0,.5,1):
        pts=[(-86.42+o,-88.85-d,z) for o in off]; px,zz=V.project(np.array(pts),P[str(sec)],V.K1)
        print(sec,d,[f'{(u-box[0])*4:.0f},{(v-box[1])*4:.0f}' if q>0 else '-' for (u,v),q in zip(px,zz)])
