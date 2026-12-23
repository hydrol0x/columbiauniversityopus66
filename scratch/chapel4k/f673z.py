from fit import *
W=west; old=json.load(open(PF)).get('oct23:1344_old') or cam('oct23:1344'); P=poses(); P['oct23:1344_old']=old; json.dump(P,open(PF,'w'))
def px(u,z): return tuple(v.project(np.array([W(u,z)]),old)[0][0])
pts=[]; 
# height anchors at several u (only the row counts: use pairs of nearby u as lines)
def hline(u0,z0,u1,z1,zt,d): return (px(u0,z0),px(u1,z1),W(u0,zt,d),W(u1,zt,d))
lines=[hline(15,56.915,17.5,56.915,56.87,-.52),hline(4.2,56.86,8.8,56.835,56.87,-.25),hline(10.5,56.81,13.5,56.80,56.87,-.25),hline(15,58.51,17.5,58.49,58.53,-.14),hline(9.5,46.47,14.5,46.475,46.77,-1.36),
 (px(14.735,54),px(14.745,48),W(14.72,54),W(14.72,48)),(px(3.44,54),px(3.45,48),W(3.48,54),W(3.48,48))]
lines+=[((2806,1612.5),(2822.5,1880),W(18.2,50.5),W(18.2,48)),((707.4,1027.),(700.,1060.),W(0,54.7),W(0,54.4))]
c=fit('oct23:1344',old,pts,lines,save=True,zprior=47.95)
def R(u,z,d=0): p=on('oct23:1344',px(u,z),0,65.65+d); return round(8.80-p[1],3),round(p[2],3)
for n,a in dict(brick_top=(16,54.63),brick_bot=(15.2,46.81),recess_top=(16,54.03),niche_apex=(16.5,50.73),band_top=(16,55.09,-.12),panel_bot=(16,55.14),panel_top=(16,56.06),corona_bot=(16,56.52,-.46),floor=(14,46.51,0),rosette=(16.47,55.62),rosL=(1.65,55.65),lampglobe=(16.55,49.9,-1.0)).items(): print(n,R(*a))
