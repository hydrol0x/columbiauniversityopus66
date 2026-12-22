from m import *
for s,L in ((1940,(('b1 rear wheel',320,310),('b1 front/2nd',345,305),('b2 far',378,302),('post',393,318),('b3 wheel L',418,328),('b3 wheel R',450,330))),(1938,(('b1',290,326),('b2',328,322),('post',343,328),('b3',370,336)))):
    for n,u,v in L: print(s,n,ground((s,u,v),39.45)[:2])
