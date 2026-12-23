from geo import *
print('Q',plan((434,390,150),(436,522,250)),foot(436,522,305)); print('small',plan((434,84,300),(436,248,300)),foot(434,84,316),foot(436,248,310))
for s in (434,436,446,924,928,930): C,R,n=PS[float(s)]; print(s,n,C.round(2),'h',round(C[2]-gz(C[0],C[1]),2),R[2].round(3))
print('T2',foot(928,72,290),foot(924,176,264)); print('T3',foot(928,330,280),foot(924,395,262)); print(plan((928,72,280),(924,176,255)),plan((928,330,270),(924,395,255)))
print('930',foot(930,470,298))
