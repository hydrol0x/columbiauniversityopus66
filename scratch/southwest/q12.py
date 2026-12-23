from m import *
for n,u,v,z in (('binA rim',98,347,40.4),('binB rim',118,345,40.4),('table1 foot',306,325,39.5),('chair back1',272,315,39.5),('chair front',300,326,39.5),('table2 foot',293,281,39.5),('chair2a',280,281,39.5),('chair2b',275,274,39.5),('lamp foot',178,284,39.6),('bin far',245,253,39.5),('low bush edge',62,258,40.6)): print(n,ground((1912,u,v),z)[:2])
print(top(1912,75,312,x=-77.6),top(1912,104,305,x=-77.6),top(1912,104,344,x=-77.6))
