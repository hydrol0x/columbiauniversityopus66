from ray import *
from scipy.optimize import least_squares
Y=-72.1
A=[(62.06,47.5,452,240),(61.40,47.5,502,243),(60.10,47.5,620,246),(65.64,47.5,215,235),(66.30,47.5,188,235),(67.48,47.5,132,234),(71.05,47.5,30,230)]
A+=[(61.35,z,505,w) for z,w in ((48.24,190),(48.76,149),(49.28,108),(49.80,72),(50.32,37))]+[(60.2,z,612,w) for z,w in ((48.24,187),(48.76,144),(49.28,103),(49.80,60),(50.32,20))]+[(62.12,z,445,w) for z,w in ((48.24,190.5),(48.76,152),(49.28,115),(49.80,79),(50.32,43))]
X=np.array([(x,Y+.07,z) for x,z,_,_ in A]); uv=np.array([(u,w) for _,_,u,w in A],float); cam=lambda q:[q[0],q[1],q[2],q[3],q[4],v.FOV,q[5]]
f=lambda q:(v.project(X,cam(q),0)[0]-uv).ravel()
r=least_squares(f,[63,-66,47.6,-90,5,0],loss='soft_l1'); print(np.round(r.x,2),'rms',np.sqrt((f(r.x)**2).mean())); print(np.round(f(r.x).reshape(-1,2),1).tolist()); P['1244']=cam(list(r.x))
print('sash y',Y+.33,{n:onu('1244',u,w,1,Y+.33 if 0 else Y-.33).tolist() for n,(u,w) in dict(rail=(400,101),railL=(290,117),sashbot=(300,226),sillbot=(300,232),glassL=(279,180),mullL=(325,180),mullR=(343,180),glassR=(396,180)).items()})
print('wall',{n:onu('1244',u,w,1,Y+.07).tolist() for n,(u,w) in dict(openL=(259,180),openR=(404,180),capbot=(300,248),capjoint=(300,241),blockL_in=(258,150),joint2=(300,289),C_L=(76,200),C_R=(108,200),C_top=(110,62)).items()})
for d in (.1,.3,.45,.6): print(d,{n:onu('1244',u,w,1,Y+d).tolist() for n,(u,w) in dict(ledgeback=(300,293),ledgenose=(300,309),blue=(300,313),ground=(300,333)).items()})
for z in (45.95,45.9): print(z,{n:onu('1244',u,w,2,z).tolist() for n,(u,w) in dict(blue_top=(300,313),blue_bot=(320,334),pale_out=(320,349)).items()})
import json; json.dump(P['1244'],open('p1244.json','w'))
