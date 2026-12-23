# depth of wall features: same bay rectified at plane Y from a level drone view (A,B,C) and from the steep view tour:1748
import sys,cv2,numpy as np; sys.path.insert(0,'.'); import orth as O
out,Y,x0,x1,z0,z1,m=sys.argv[1],*map(float,sys.argv[2:8]); a=[]
for f in sys.argv[8:]:
    r=O.ortho(f,Y,x0,x1,z0,z1,m); r=O.ruler(r,x1,z1,m,.5 if m>60 else 1); cv2.putText(r,f,(40,30),0,.6,(0,255,0),2); a.append(r)
h=min(q.shape[0] for q in a); w=min(q.shape[1] for q in a); cv2.imwrite(out,np.hstack([q[:h,:w] for q in a]),[1,93]); print(h,w)
