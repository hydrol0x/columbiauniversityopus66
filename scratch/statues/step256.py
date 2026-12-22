import numpy as np
from scipy.optimize import least_squares
F=342.0
# (k, kind) rows: foot of riser k (0 = landing) and nosing of step k
L=dict(foot=[346.5,317,294,275,260,247,236.5,227.5],nose=[331.5,303.3,281.8,264.6,251.4,239.4,230,221.5]); R=dict(foot=[341,313,291,274,259,247.3,236.7,228.4],nose=[326,300.3,280.3,264,250.7,239.7,230.8,222.5])
def rows(h,d,t,r,p,k,nose): z=(k+1)*r if nose else k*r; y=d+k*t; a=np.arctan2(h-z,y)+p; return 180+F*np.tan(a)
for nm,D in (('left',L),('right',R)):
    for r in (.142,.150,.155,.160):
        def f(q): 
            h,d,t,p=q; k=np.arange(8); return np.r_[rows(h,d,t,r,p,k,0)-D['foot'],rows(h,d,t,r,p,k,1)-D['nose']]
        s=least_squares(f,[1.4,3.6,.4,.075],loss='soft_l1'); h,d,t,p=s.x; print(nm,'r',r,'cam height over landing %.2f  dist to first riser %.2f  tread %.3f  pitch %.2f deg  rms %.2f px'%(h,d,t,np.degrees(p),np.sqrt((f(s.x)**2).mean())),np.round(f(s.x),1).tolist() if r==.142 else '')
# pedestal: marble slab 1.82 wide -> depth
for w,px,n in ((1.82,154.5,'marble'),): print(n,'depth',w*F/px)
