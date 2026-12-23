# ov.py OUT SEC x0 y0 x1 y1 k [pose json list] : overlay only, side by side with the frame
import sys,json,numpy as np,cv2; sys.path.insert(0,'.'); import cmp
o,sec=sys.argv[1:3]; x0,y0,x1,y1=[int(v)*2 for v in sys.argv[3:7]]; k=float(sys.argv[7]); cam=json.load(open(sys.argv[8])) if len(sys.argv)>8 else None
if cam: cam=cam[:5]+[55.5,cam[5]]
a,c=cmp.render(sec,cam); u=cmp.frame(sec,c[5]); e=cmp.edges(a); ov=u.copy(); ov[e]=(ov[e]*.3+np.array([80,40,255])*.7).astype(np.uint8)
cv2.imwrite(o,np.hstack([cv2.resize(t[y0:y1,x0:x1],None,fx=k/2,fy=k/2,interpolation=cv2.INTER_CUBIC) for t in (u,ov)]))
