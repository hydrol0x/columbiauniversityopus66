from geo import *
q='tour:162'
for nm,y,us in (('S row',-101.15,[152,336,525,717,908,1117,1326,1530]),('N row',-94.95,[74,211,348,487,625,767,912,1064,1216,1368,1526,1680])):
    x=[ony(q,u/1.06,1500,y)[0] for u in us]; print(nm,np.round(x,2),'d',np.round(np.diff(x),2),'mean',round((x[-1]-x[0])/(len(x)-1),3))
q='tour:108'
us=[158,343,490,618,721,807,885,952,1013,1067,1108,1157,1248]; x=[ony(q,(u/.66)+960,1500,-94.95)[0] for u in us]; print('108 N row',np.round(x,2),np.round(np.diff(x),2))
us=[80,515,778,957,1102,1202,1285,1347,1397,1442,1478]; x=[ony(q,(u/.66)+960,1500,-101.15)[0] for u in us]; print('108 S row',np.round(x,2),np.round(np.diff(x),2))
