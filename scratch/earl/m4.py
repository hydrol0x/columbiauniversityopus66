from ph3 import *
p=np.load('ph3.npy'); c=Cam(p)
def oncyl(u,v,r,cx=C):
    d=c.ray(u,v); o=p[:3]; a=d[0]**2+d[1]**2; b=2*((o[0]-cx[0])*d[0]+(o[1]-cx[1])*d[1]); q=(o[0]-cx[0])**2+(o[1]-cx[1])**2-r*r; D=b*b-4*a*q
    if D<0: return None
    t=(-b-math.sqrt(D))/(2*a); P=o+d*t; return round(math.degrees(math.atan2(P[1]-cx[1],P[0]-cx[0])),2),round(P[2],2)
def rad(u,cx=C):   # radius whose right tangent is at u
    r=c.ray(u,2000)[:2]; r/=np.hypot(*r); d=np.array(cx)-p[:2]; return round(abs(d[0]*r[1]-d[1]*r[0]),3)
def axz(u,v,cx=C):   # z at the plane through the axis facing the camera
    r=c.ray(u,v); d=np.array(cx)-p[:2]; D=np.hypot(*d); t=D*D/(r[0]*d[0]+r[1]*d[1]); return round(p[2]+r[2]*t,2)
print('drum radii: cornice',rad(3297),'corona',rad(3290),'pilaster at',rad(3272),'wall',rad(3262))
R=rad(3270)
for n,u,v in (('pil1 L',2833,1360),('pil1 R',2911,1360),('disc L',2745,1370),('disc R',2835,1370),('disc top',2790,1325),('disc bot',2790,1413),('oc L',2919,1375),('oc R',3012,1375),('oc top',2966,1328),('oc bot',2976,1431),('oc in L',2936,1370),('oc in R',2996,1375),('pil2 L',3027,1375),('pil2 R',3076,1375),('pil3 L',3161,1395),('pil3 R',3199,1395),('pil4',3245,1420),('pil 0R',2705,1360),('pil 0L',2668,1360), ('disc3 L',3081,1400),('disc3 R',3142,1420),('oc4 L',3195,1440),('oc4 R',3237,1450),
  ('base top',2850,1430),('base bot',2850,1453),('cap top',2860,1298),('cap bot',2860,1306),('brick top',2790,1300)): print(n,oncyl(u,v,7.75))
for n,u,v,r in (('corona bottom edge',2850,1262,8.2),('corona top',2850,1247,8.3),('sima top',2850,1240,8.39),('band1 top/copper step',2850,1213,7.9),('band2',2850,1195,7.6)): print(n,oncyl(u,v,r))
print('lantern: ball r',(rad(2766)+rad(2723))/2,'z',axz(2745,746),axz(2745,788),'neck ring r',rad(2759.5),axz(2740,792),axz(2740,806),'spire base r',rad(2771),axz(2745,846))
for n,u,v in (('attic edge',2817,865),('attic bot',2817,878),('cornice',2834,905),('corn bot',2820,925),('pil cap top',2820,943),('pil shaft',2814,960),('scroll foot',2837,1075),('base',2836,1077)): print(n,rad(u),axz(u,v))
print('lantern front: v at axis'); 
for n,v in (('attic top',851),('attic bot',870),('cornice bottom front',892),('frieze bot',917),('cap top',918),('glass top',935),('glass bot',1050),('plinth',1062)): print(n, axz(2745,v))
for u,v in ((2850,1082),(2900,1093),(2950,1111),(3000,1137),(3050,1172),(3100,1217),(3130,1243),(3150,1258),(3200,1290),(3250,1333),(3280,1370)): print('dome',rad(u),axz(u,v))
