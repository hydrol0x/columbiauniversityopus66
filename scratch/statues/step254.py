import numpy as np
from scipy.optimize import least_squares
F=342.; r=.152
for nm,no,fo in (('left',[347.6,331.6,317.6,306.7,297.7],[341.4,326.6,314.5,304.6,296.3]),('right',[347.2,332.2,320.0,309.9,301.5,294.3],[341.3,328.6,317.6,308.0,300.0,291.8])):
    no,fo=np.array(no),np.array(fo); k=np.arange(len(no))
    for pf in (None,19.008):
        def f(q):
            h,d,t=q[:3]; p=np.radians(q[3] if pf is None else pf); R=lambda z,y:180+F*np.tan(np.arctan2(h-z,y)-p+0) if 0 else 180+F*np.tan(np.arctan2(h-z,y)+p)
            return np.r_[R(k*r,d+k*t)-no,R(k*r,d+(k+1)*t)-fo]
        s=least_squares(f,[.8,3.6,.53]+([15.] if pf is None else []),loss='soft_l1'); print(nm,pf,s.x.round(3),'t/r %.2f'%(s.x[2]/r),'rms %.2f'%np.sqrt((f(s.x)**2).mean()))
