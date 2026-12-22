from geo import *
np.set_printoptions(suppress=True,precision=2)
q='tour:1266'
f=lambda u,v:(u/.95,1150+(v-900)/.95)
print('lamp', gnd(q,*f(1150,1190)))
for nm,L in (('S near lawn along walk',[(360,1715),(507,1578),(618,1473),(718,1403)]),('its W edge',[(337,1410)]),('S far lawn walk',[(770,1348),(813,1307),(848,1275),(870,1250)]),('S far lawn E edge',[(437,1360),(68,1370)]),('S far arc',[(738,1243),(640,1230),(595,1214)]),
   ('N near walk',[(1780,1755),(1662,1615),(1588,1497),(1535,1415),(1488,1353)]),('N near W edge',[(1773,1335)]),('N far walk',[(1441,1310),(1423,1277),(1406,1250),(1393,1225)]),('N far E edge',[(1717,1297)]),('N far arc',[(1509,1213),(1590,1194),(1622,1180)]),('far S lawn W corner etc',[(243,1205),(50,1212)])):
    P=[gnd(q,*f(*p)) for p in L]; print(nm,[p.round(2).tolist() for p in P],[round(float(np.linalg.norm(b-a)),2) for a,b in zip(P,P[1:])])
