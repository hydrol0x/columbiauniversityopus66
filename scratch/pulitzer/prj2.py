from eave import *
def P(sec,x,y,z): c=Po[str(sec)]; f=180/math.tan(math.radians(c[5])/2); q=basis(c[3],c[4],c[6])@(np.array([x,y,z])-np.array(c[:3])); return round(q[0]/q[2]*f+320,1),round(q[1]/q[2]*f+180,1)
