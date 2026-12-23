from pnp import *
E=-54.42; S=-241.82
wx=[(1190,211),(1048,254),(946,283),(875,299),(819,311),(775,323),(737,331)]
H=lambda z:((E,-196.,z),(E,S,z)); base=[((E,S,50.49),(661,222)),((E,S,43.49),(661,366)),((E,S,55.79),(657,118))]
L=[(*H(43.49),(1200,276)),(*H(43.49),(850,337)),(*H(50.49),(870,62)),(*H(50.49),(760,143)),(*V(E,S),(661,300))]
for k0 in range(6,11):
  for corner in (0,1):
    pts=base+[((E,-197.6-2.55*(k0+i),44.4),p) for i,p in enumerate(wx)]; ln=L+([(*V(-55.2,-259.25),(579,250))]*2 if corner else [])
    best=None
    for g in ([-44,-206,41.6,-105,8,0],[-46,-203,41.6,-100,6,0],[-43,-203,41.6,-105,6,0],[-41,-208,41.6,-110,4,0]):
        c=solve(g,pts,ln,zg=39.97,wz=3,verbose=False); r=np.sqrt(np.mean(np.concatenate([(proj([p for p,_ in pts],c)-[q for _,q in pts]).ravel()])**2))
        if best is None or r<best[0]: best=(r,c)
    r,c=best; print(k0,corner,round(r,2),np.round(c,2).tolist(),'SE x',proj([[-55.2,-259.25,50]],c)[0].round(1).tolist(),'NE',proj([[-55.2,-243.85,50]],c)[0].round(1).tolist())
