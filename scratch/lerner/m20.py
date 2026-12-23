from pnp import *
A=np.array([-43.2,-210.94,42.03,-108.24,3.23,2.32]); B=np.array([-42.34,-213.61,41.98,-110.47,3.75,3.56])
for n,c in (('A',A),('B',B)):
    print(n,{(x,y,z):proj([[x,y,z]],c)[0].round(1).tolist() for x,y in ((-51.1,-255.5),(-51.1,-244.2),(-55.2,-259.25),(-48,-262)) for z in (40,43.4)})
    print([np.round(on((u,386),c,1,y),2).tolist() for u in (530,587) for y in (-250,-255,-262)])
