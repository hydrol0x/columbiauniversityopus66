import numpy as np,math
from scipy.optimize import least_squares
R=[((-57.27,4.29),153.67),((-57.27,5.74),150.19),((-57.27,-5.06),-177.29)]
w=lambda a:(a+180)%360-180
r=least_squares(lambda q:[w(math.degrees(math.atan2(y-q[1],x-q[0]))+q[2]-a) for (x,y),a in R],[-42,-4,0]); x,y,d=r.x; print('cam',r.x.round(2),r.cost)
z=46.0+math.hypot(-57.27-x,5.0-y)*math.tan(math.radians(5.54)); print('z',z)
def ray(n,a,e,X=None,Y=None,Z=None):
    a=math.radians(a-d); c,s=math.cos(a),math.sin(a)
    t=(X-x)/c if X is not None else (Y-y)/s if Y is not None else (Z-z)/math.tan(math.radians(e)); print(n,'x %.2f y %.2f z %.2f dist %.1f'%(x+t*c,y+t*s,z+t*math.tan(math.radians(e)),t))
for n,a,e in [('N lant top',146.3,2.95),('roof L',147.5,1.14),('roof R',145.15,1.14),('body L',146.86,.75),('body R',145.6,.75),('base',146.34,-.48)]: ray(n,a,e,X=-61.5)
for n,a,e in [('N hedge disc L',149.9,-.73),('disc R',144.1,-.67)]: ray(n,a,e,X=-60.5)
for n,a,e in [('S roof R',-167.89,.37),('S body L',-166.14,-.69)]: ray(n,a,e,X=-61.7)
for n,a,e in [('bush1 L',-166.62,-2.14),('bush1 R',-171.83,-2.33),('bush2 R',-177.52,-1.73)]: ray(n,a,e,X=-61)
for n,a,e in [('bench L',-167.28,-6.1),('bench R',-175.11,-6.08)]: ray(n,a,e,X=-57.5)
import sys; sys.path.insert(0,'.'); 
