from ov import *
import sys
cx,cy,ri,ha=[float(a) for a in sys.argv[1:5]]
P=[(ri,0),(ri,.38),(ri-.05,.42),(ri-.04,.47),(ri+.48,.45),(ri+.62,1.08),(ri+1.0,1.1),(ri+1.0,.5)]
cols=[(0,255,255),(0,255,0),(0,200,0),(0,200,0),(255,255,0),(0,0,255),(255,0,255),(255,0,255)]
z=46.285; polys=[]
for (r,h),c in zip(P,cols):
    if h in(.42,.47): continue
    polys.append(([(cx+r*np.cos(a),cy+r*np.sin(a),z+h) for a in np.radians(np.linspace(-ha,ha,30))],c))
for e in (-1,1): polys.append(([(cx+r*np.cos(np.radians(e*ha)),cy+r*np.sin(np.radians(e*ha)),z+h) for r,h in P],(255,255,255)))
for k in range(1,5):
    a=np.radians(-ha+2*ha*k/5); polys.append(([(cx+r*np.cos(a),cy+r*np.sin(a),z+h) for r,h in P[:6]],(255,128,0)))
polys.append(([(37.1,159.44,46.88),(37.1,146.4,46.88)],(0,128,255)))
cv2.imwrite('t.jpg',stack([shot(676,polys,(0,700,3840,1900)),shot(582,polys,(1200,900,3840,1900)),shot(584,polys,(2400,1000,3840,1800))],1500))
