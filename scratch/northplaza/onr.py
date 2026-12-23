from ray import *
RC=np.array([.27,125.8])
def onr(s,u,w,R):
    o,d=ray(s,u,w); a=d[:2]@d[:2]; q=o[:2]-RC; b=2*q@d[:2]; c=q@q-R*R; D=b*b-4*a*c
    if D<0: return None
    t=(-b-D**.5)/2/a; p=o+d*t; g=np.degrees(np.arctan2(p[1]-RC[1],p[0]-RC[0])); return round(float(g*np.pi/180*R),2),round(float(p[2]),2)
