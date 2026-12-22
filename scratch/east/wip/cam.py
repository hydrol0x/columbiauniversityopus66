import numpy as np
from scipy.optimize import least_squares
pts=[((75,568),(162.5,-403.0,82.9)),((680,296),(166.5,-430.3,94.2)),((1450,387),(213.4,-446,92.8)),((1591,402),(231.9,-445.9,92.8)),((1521,498),(222.7,-445.8,87.5)),((1655,502),(241.1,-445.7,87.5)),
((1240,130),(163.3,-455.9,100.5)),((950,127),(163.5,-444.6,100.5)),((1436,572),(177.8,-460.2,83.0)),((1305,130),(165.1,-459.0,100.5)),((1418,163),(178.8,-457.9,100.5)),((1640,474),(267.7,-430.7,90.4))]
W,H=2048,1366
def R(y,p,r):
    f=np.array([np.cos(p)*np.sin(y),np.cos(p)*np.cos(y),np.sin(p)]); s=np.cross(f,[0,0,1]); s/=np.linalg.norm(s); u=np.cross(s,f); s2=s*np.cos(r)+u*np.sin(r); u2=u*np.cos(r)-s*np.sin(r); return s2,u2,f
def proj(q,X):
    s,u,f=R(*q[3:6]); d=np.asarray(X,float)-q[:3]; z=d@f; return np.stack([W/2+q[6]*(d@s)/z,H/2-q[6]*(d@u)/z],-1)
U=np.array([p[0] for p in pts],float); X=np.array([p[1] for p in pts],float)
best=None
for x in (60,100,20):
  for y in (-470,-500,-540):
    q0=[x,y,75,np.arctan2(200-x,-430-y),0,0,2200]
    r=least_squares(lambda q:(proj(q,X)-U).ravel(),q0,loss='soft_l1',f_scale=6,x_scale=[50,50,20,.3,.1,.05,500])
    if best is None or r.cost<best.cost: best=r
q=best.x; print(best.cost,q); print(np.round(proj(q,X)-U,1))
np.save('/tmp/claude-0/s/948675706019/scratchpad/east/cam01101.npy',q)
def ray(px,py): s,u,f=R(*q[3:6]); d=f*q[6]+s*(px-W/2)-u*(py-H/2); return d
def onx(px,py,x): d=ray(px,py); t=(x-q[0])/d[0]; p=q[:3]+t*d; return round(p[1],2),round(p[2],2)
def ony(px,py,y): d=ray(px,py); t=(y-q[1])/d[1]; p=q[:3]+t*d; return round(p[0],2),round(p[2],2)
if __name__=='__main__':
    print('front plane 164.5:')
    for n,p,x in [('cornice bottom N',(200,597),164.5),('cornice top N',(200,565),163.9),('string under slits N',(200,703),164.5),('slits N top',(200,628),164.5),('slits N bot',(200,680),164.5),('blind arch apex N1',(200,758),164.5),('blind lancet slit top',(202,775),164.6),('slit bottom',(202,862),164.6),('grisaille N apex',(415,728),164.5),('gris inner apex',(418,748),164.8),('gris sill',(410,1010),164.8),('gris mid circle bottom',(418,835),165),
     ('rose centre',(658,855),165),('rose right',(766,855),165),('rose left',(546,855),165),('rose top',(655,722),165),('rose bottom',(660,994),164.6),('big arch apex outer',(648,633),164.4),('big arch inner apex',(648,665),164.6),('spring left outer',(515,790),164.4),('sill string z',(640,1050),164.3),('gallery arch apex',(540,1078),164.4),('gallery floor',(640,1200),164.2),('gris S apex',(888,735),164.5),('gris S sill',(890,1025),164.8),
     ('gable apex centre portal',(605,1060),160.5),('crucifix top',(608,912),160.5),('gable string',(800,1210),162),('S gable portal apex',(1047,1200),160.5),('brick band N',(670,440),166.5),('gable lancets top',(640,465),166.5),('gable lancets bot',(640,518),166.5),
     ('S tower string1',(1100,722),164),('biforia top',(1060,610),164),('biforia bot',(1060,690),164),('blind arch S apex',(1053,748),164),('blind arch S bottom',(1053,1048),164),('belfry arch top',(1063,415),164.4),('belfry bot',(1063,535),164.4),('belfry top parapet',(1080,362),164.4),('tower cornice z',(1090,290),164.4),('tower cornice low',(1100,570),163),
     ('pinnacle top A',(307,880),162.2),('pin B',(454,885),162.2),('pin C',(779,898),162.2),('pin D',(940,898),161.5),('pin E',(1188,905),161.5),('pin base',(779,1210),162),('niche2 top N',(466,640),163),('niche2 bottom',(462,812),163),('niche S top',(793,645),163),('roundel1',(418,641),164.4),('roundel2',(546,641),164.4),('roundel3',(752,641),164.4),('roundel4',(893,641),164.4)]:
        print('%-26s'%n,onx(*p,x))
    print('S side y=-452.4 / -446.4')
    for n,p,y in [('chapel parapet?',(1600,895),-452.4),('strong ledge',(1600,765),-448.9),('top ledge',(1570,632),-448.9),('crossing arch apex',(1880,602),-450),('infill apex',(1882,680),-448)]: print(n,ony(*p,y))
